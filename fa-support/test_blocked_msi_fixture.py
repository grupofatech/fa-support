import hashlib,json,tempfile,unittest
from pathlib import Path
from generate_blocked_msi_fixture import generate,validate
HEADER=Path(__file__).with_name("windows-release.h")

class FixtureTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.payload=self.root/"payload";self.payload.mkdir()
        self.content=b"engineering fixture\n"
        (self.payload/"hello.txt").write_bytes(self.content)
        self.row=dict(path="hello.txt",size=len(self.content),sha256=hashlib.sha256(self.content).hexdigest())
        self.manifest=dict(fixture_only=True,install_admission=False,files=[self.row])
    def tearDown(self): self.tmp.cleanup()
    def test_generate(self):
        p=self.root/"manifest.json";p.write_text(json.dumps(self.manifest))
        out=self.root/"out";plan=generate(self.payload,p,out,HEADER)
        self.assertFalse(plan["install_admission"])
        self.assertIn("0\tEngineering fixture",(out/"tables/LaunchCondition.idt").read_text())
        self.assertNotIn("InstallFiles",(out/"tables/InstallExecuteSequence.idt").read_text())
        self.assertFalse((out/"tables/ServiceInstall.idt").exists())
        self.assertEqual((out/"fixture/F0001").read_bytes(),self.content)
        self.assertNotIn(str(self.root),(out/"payload.ddf").read_text())
        with self.assertRaises(ValueError): generate(self.payload,p,out,HEADER)
    def test_admission_denied(self):
        self.manifest["install_admission"]=True
        with self.assertRaises(ValueError): validate(self.payload,self.manifest)
    def test_nonfixture_denied(self):
        self.manifest["fixture_only"]=False
        with self.assertRaises(ValueError): validate(self.payload,self.manifest)
    def test_path_denied(self):
        for path in ("../hello.txt","C:/hello.txt","CON.txt","hello.txt.","a\\hello.txt","hello.exe"):
            self.row["path"]=path
            with self.assertRaises(ValueError): validate(self.payload,self.manifest)
    def test_duplicate_denied(self):
        self.manifest["files"].append(dict(self.row))
        with self.assertRaises(ValueError): validate(self.payload,self.manifest)
    def test_tamper_denied(self):
        (self.payload/"hello.txt").write_bytes(b"changed")
        with self.assertRaises(ValueError): validate(self.payload,self.manifest)
    def test_binary_denied(self):
        content=b"MZ\x00fake"
        (self.payload/"hello.txt").write_bytes(content)
        self.row.update(size=len(content),sha256=hashlib.sha256(content).hexdigest())
        with self.assertRaises(ValueError): validate(self.payload,self.manifest)
if __name__=="__main__":unittest.main()
