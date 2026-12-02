import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from verify_portable_receipt import verify

class ReceiptTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.manifest=self.root/"manifest.json"
        self.path=self.root/"receipt.json"
        self.pin="a"*64
        self.manifest.write_text(json.dumps({"distribution_admission":False,"files":[
            {"path":"FASupport.exe","size":5,"sha256":hashlib.sha256(b"inert").hexdigest()}]}),
            encoding="utf-8")
        flags={"install_admission":False,"distribution_admission":False}
        self.receipt={"status":"PORTABLE_JOINT_AUDIT_PASS_NOT_ADMITTED",
                      "manifest_sha256":hashlib.sha256(self.manifest.read_bytes()).hexdigest(),
                      "runtime_integration":False,**flags,
                      "blob":{"status":"PORTABLE_BLOB_AUDIT_PASS_NOT_ADMITTED",
                              "files":1,"uncompressed_bytes":5,"blob_sha256":self.pin,
                              "entry_point":"fasupport.exe",**flags},
                      "tree":{"status":"PORTABLE_TREE_AUDIT_PASS_NOT_ADMITTED",
                              "files":1,"bytes":5,**flags}}
    def write(self,obj=None):
        self.path.write_text(json.dumps(self.receipt if obj is None else obj),encoding="utf-8")
    def check(self):
        return verify(self.path,self.manifest,self.pin)
    def test_valid_receipt(self):
        self.write()
        self.assertEqual(self.check()["files"],1)
        self.assertFalse(self.check()["distribution_admission"])
    def test_partial_json(self):
        self.path.write_text('{"status":',encoding="utf-8")
        with self.assertRaises(ValueError):self.check()
    def test_unpublished_name(self):
        self.path=self.root/".receipt.partial"
        self.write()
        with self.assertRaises(ValueError):self.check()
    def test_duplicate_json_field(self):
        self.write()
        raw=self.path.read_text(encoding="utf-8")
        self.path.write_text(raw[:-1]+',"distribution_admission":false}',encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"Duplicate JSON key"):self.check()
    def test_admission_flags(self):
        for section in (None,"blob","tree"):
            for field in ("install_admission","distribution_admission"):
                for value in (True,0,None):
                    with self.subTest(section=section,field=field,value=value):
                        r=copy.deepcopy(self.receipt)
                        (r if section is None else r[section])[field]=value
                        self.write(r)
                        with self.assertRaises(ValueError):self.check()
    def test_runtime_claim_rejected(self):
        self.receipt["runtime_integration"]=True
        self.write()
        with self.assertRaises(ValueError):self.check()
    def test_manifest_mismatch(self):
        self.write()
        self.manifest.write_bytes(self.manifest.read_bytes()+b"\n")
        with self.assertRaisesRegex(ValueError,"Manifest pin"):self.check()
    def test_blob_pin_mismatch(self):
        self.write()
        with self.assertRaisesRegex(ValueError,"Independent blob pin"):
            verify(self.path,self.manifest,"b"*64)
    def test_wrong_count_and_type(self):
        for value in (2,True,1.0):
            self.receipt["blob"]["files"]=value
            self.write()
            with self.assertRaises(ValueError):self.check()
    def test_wrong_size(self):
        self.receipt["tree"]["bytes"]=6
        self.write()
        with self.assertRaises(ValueError):self.check()
    def test_extra_field(self):
        self.receipt["approval"]="forged"
        self.write()
        with self.assertRaises(ValueError):self.check()
    def test_missing_field(self):
        del self.receipt["tree"]["status"]
        self.write()
        with self.assertRaises(ValueError):self.check()
    def test_nonstandard_number(self):
        self.receipt["tree"]["bytes"]=float("nan")
        self.write()
        with self.assertRaisesRegex(ValueError,"Nonstandard JSON"):self.check()
