import hashlib
import tempfile
import unittest
from pathlib import Path
from prepare_client_cabinet import validate, stage, verify_extracted

class ClientCabinetTests(unittest.TestCase):
    def manifest(self):
        return {"source_commit":"a"*40,"install_admission":False,"distribution_admission":False,
                "files":[{"path":"app.exe","size":4,"sha256":hashlib.sha256(b"test").hexdigest()}]}
    def test_manifest(self):
        self.assertEqual(len(validate(self.manifest(),["app.exe"])),1)
    def test_admitted_denied(self):
        m=self.manifest();m["install_admission"]=True
        with self.assertRaises(ValueError):
            validate(m,["app.exe"])
    def test_traversal_denied(self):
        m=self.manifest();m["files"][0]["path"]="../app.exe"
        with self.assertRaises(ValueError):
            validate(m,["../app.exe"])
    def test_extra_denied(self):
        with self.assertRaises(ValueError):
            validate(self.manifest(),["app.exe","extra.dll"])
    def test_roundtrip_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);payload=root/"payload";payload.mkdir()
            (payload/"app.exe").write_bytes(b"test")
            plan=stage(payload,validate(self.manifest(),["app.exe"]),root/"staged")
            self.assertEqual(verify_extracted(plan,root/"staged"/"files"),1)
            (root/"staged"/"files"/"F0001").write_bytes(b"fail")
            with self.assertRaises(ValueError):
                verify_extracted(plan,root/"staged"/"files")
