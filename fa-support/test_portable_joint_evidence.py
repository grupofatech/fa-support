import hashlib
import json
import tempfile
import os
from concurrent.futures import ThreadPoolExecutor
import unittest
from pathlib import Path
from unittest.mock import patch
from qualify_portable_evidence import record, publish_receipt

try:
    import brotli
except ImportError:
    brotli=None

@unittest.skipIf(brotli is None,"Brotli audit dependency not installed")
class JointEvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.tree=self.root/"tree"
        self.tree.mkdir()
        self.blob=self.root/"blob.bin"
        self.manifest=self.root/"manifest.json"
        self.output=self.root/"receipt.json"
        self.data=b"inert engineering fixture"
        name=b"FASupport.exe"
        data=brotli.compress(self.data)
        self.blob.write_bytes(b"rustdesk"+len(name).to_bytes(4,"big")+name+
                              len(data).to_bytes(4,"big")+data+
                              hashlib.md5(self.data).hexdigest().encode()+b"rustdesk"+name)
        (self.tree/name.decode()).write_bytes(self.data)
        self.manifest.write_text(json.dumps({"distribution_admission":False,"files":[
            {"path":name.decode(),"size":len(self.data),"sha256":hashlib.sha256(self.data).hexdigest()}]}),
            encoding="utf-8")
    def run_gate(self):
        return record(self.blob,self.tree,self.manifest,self.output)
    def test_success_only_nonadmitted(self):
        r=self.run_gate()
        self.assertEqual(r["status"],"PORTABLE_JOINT_AUDIT_PASS_NOT_ADMITTED")
        self.assertFalse(r["distribution_admission"])
        self.assertFalse(r["runtime_integration"])
        self.assertEqual(json.loads(self.output.read_text(encoding="utf-8")),r)
    def test_corrupt_blob_stops_before_tree(self):
        self.blob.write_bytes(b"invalid")
        with patch("qualify_portable_evidence.verify_tree") as tree:
            with self.assertRaises(ValueError): self.run_gate()
            tree.assert_not_called()
        self.assertFalse(self.output.exists())
    def test_tree_mismatch_no_receipt(self):
        (self.tree/"FASupport.exe").write_bytes(b"x"*len(self.data))
        with self.assertRaises(ValueError): self.run_gate()
        self.assertFalse(self.output.exists())
    def test_read_failure_no_receipt(self):
        with patch("qualify_portable_evidence.verify_tree",side_effect=OSError("injected read failure")):
            with self.assertRaises(OSError): self.run_gate()
        self.assertFalse(self.output.exists())
    def test_missing_file_no_receipt(self):
        (self.tree/"FASupport.exe").unlink()
        with self.assertRaises(ValueError): self.run_gate()
        self.assertFalse(self.output.exists())
    def test_existing_receipt_preserved(self):
        self.output.write_bytes(b"previous receipt")
        with self.assertRaises(FileExistsError):self.run_gate()
        self.assertEqual(self.output.read_bytes(),b"previous receipt")
    def test_receipt_io_failure_propagates(self):
        self.output=self.root/"missing-parent"/"receipt.json"
        with self.assertRaises(OSError): self.run_gate()
        self.assertFalse(self.output.exists())

    def test_sync_failure_never_publishes(self):
        with patch("qualify_portable_evidence.os.fsync",side_effect=OSError("injected sync failure")):
            with self.assertRaises(OSError): self.run_gate()
        self.assertFalse(self.output.exists())
        self.assertEqual(list(self.root.glob("*.partial")),[])
    def test_publication_failure_never_publishes(self):
        with patch("qualify_portable_evidence.os.link",side_effect=OSError("unsupported filesystem")):
            with self.assertRaises(OSError): self.run_gate()
        self.assertFalse(self.output.exists())
        self.assertEqual(list(self.root.glob("*.partial")),[])
    def test_race_preserves_other_writer(self):
        real_link=os.link
        def concurrent_writer(src,dst):
            Path(dst).write_bytes(b"other writer")
            real_link(src,dst)
        with patch("qualify_portable_evidence.os.link",side_effect=concurrent_writer):
            with self.assertRaises(FileExistsError): self.run_gate()
        self.assertEqual(self.output.read_bytes(),b"other writer")
        self.assertEqual(list(self.root.glob("*.partial")),[])
    def test_complete_before_publication(self):
        real_link=os.link
        def inspect(src,dst):
            self.assertFalse(Path(dst).exists())
            self.assertEqual(json.loads(Path(src).read_text(encoding="utf-8"))["status"],
                             "PORTABLE_JOINT_AUDIT_PASS_NOT_ADMITTED")
            real_link(src,dst)
        with patch("qualify_portable_evidence.os.link",side_effect=inspect):
            self.run_gate()
        self.assertEqual(list(self.root.glob("*.partial")),[])
    def test_two_writers_exactly_one_success(self):
        def write(i):
            try:
                publish_receipt(self.output,{"writer":i})
                return True
            except FileExistsError:
                return False
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes=list(pool.map(write,[1,2]))
        self.assertEqual(sum(outcomes),1)
        self.assertIn(json.loads(self.output.read_text(encoding="utf-8"))["writer"],[1,2])
        self.assertEqual(list(self.root.glob("*.partial")),[])
    def test_serialization_failure_never_publishes(self):
        with self.assertRaises(ValueError):publish_receipt(self.output,{"invalid":float("nan")})
        self.assertFalse(self.output.exists())
        self.assertEqual(list(self.root.glob("*.partial")),[])
