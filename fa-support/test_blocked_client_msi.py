import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from generate_blocked_client_msi import generate

class BlockedClientMsiTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.staged=self.root/"staged";self.staged.mkdir()
        data=b"fake client binary"
        (self.staged/"F0001").write_bytes(data)
        self.manifest=self.root/"manifest.json"
        self.obj={"package_mode":"BLOCKED_ENGINEERING_ONLY","install_admission":False,"distribution_admission":False,
                  "source_commit":"a"*40,"files":[{"path":"bin/client.exe","size":len(data),
                  "sha256":hashlib.sha256(data).hexdigest()}]}
        self.manifest.write_text(json.dumps(self.obj),encoding="utf-8")
        self.header=Path(__file__).with_name("windows-release.h")
    def tearDown(self): self.tmp.cleanup()
    def test_generates_only_blocked_tables(self):
        out=self.root/"out"
        plan=generate(self.staged,self.manifest,out,self.header,["bin/client.exe"])
        self.assertFalse(plan["install_admission"])
        self.assertFalse(plan["distribution_admission"])
        self.assertIn("0\tF A Support engineering package",(out/"tables/LaunchCondition.idt").read_text())
        self.assertEqual((out/"tables/InstallExecuteSequence.idt").read_text().splitlines()[-1],
                         "LaunchConditions\t\t100")
        self.assertFalse((out/"tables/CustomAction.idt").exists())
        self.assertEqual((out/"payload/F0001").read_bytes(),b"fake client binary")
    def test_rejects_install_admission(self):
        self.obj["install_admission"]=True;self.manifest.write_text(json.dumps(self.obj))
        with self.assertRaises(ValueError): generate(self.staged,self.manifest,self.root/"out",self.header,["bin/client.exe"])
    def test_rejects_distribution_admission(self):
        self.obj["distribution_admission"]=True;self.manifest.write_text(json.dumps(self.obj))
        with self.assertRaises(ValueError): generate(self.staged,self.manifest,self.root/"out",self.header,["bin/client.exe"])
    def test_rejects_wrong_package_mode(self):
        self.obj["package_mode"]="RELEASE";self.manifest.write_text(json.dumps(self.obj))
        with self.assertRaises(ValueError): generate(self.staged,self.manifest,self.root/"out",self.header,["bin/client.exe"])
    def test_rejects_inventory_mismatch(self):
        with self.assertRaises(ValueError): generate(self.staged,self.manifest,self.root/"out",self.header,["other.exe"])
    def test_rejects_payload_tampering(self):
        (self.staged/"F0001").write_bytes(b"tampered")
        with self.assertRaises(ValueError): generate(self.staged,self.manifest,self.root/"out",self.header,["bin/client.exe"])
    def test_rejects_extra_staged_file(self):
        (self.staged/"F0002").write_bytes(b"extra")
        with self.assertRaises(ValueError): generate(self.staged,self.manifest,self.root/"out",self.header,["bin/client.exe"])
    def test_rejects_existing_output(self):
        out=self.root/"out";out.mkdir()
        with self.assertRaises(ValueError): generate(self.staged,self.manifest,out,self.header,["bin/client.exe"])

if __name__=="__main__": unittest.main()
