import unittest
from generate_transactional_client_msi import contract

class TransactionalMsiTests(unittest.TestCase):
    def setUp(self):
        self.m={"source_commit":"a"*40,"package_mode":"BLOCKED_ENGINEERING_ONLY",
                "install_admission":False,"distribution_admission":False,
                "files":[{"path":"FASupport.exe","size":8,"sha256":"b"*64}]}
        self.paths=["FASupport.exe"]
        self.identity={"ProductName":"F A Support","Manufacturer":"F A Tecnologia","ProductVersion":"0.1.0"}
    def model(self):
        return contract(self.m,self.paths,self.identity)
    def test_block_and_transaction(self):
        s,p=self.model()
        self.assertFalse(p["install_admission"])
        self.assertIn(["0","Transactional candidate: installation is not admitted."],s["LaunchCondition"][3])
        seq={r[0]:r[2] for r in s["InstallExecuteSequence"][3]}
        self.assertLess(seq["InstallInitialize"],seq["InstallFiles"])
        self.assertLess(seq["InstallFiles"],seq["InstallFinalize"])
        self.assertNotIn("StartServices",seq)
        self.assertNotIn("CustomAction",s)
    def test_manual_dedicated_service(self):
        s,_=self.model()
        self.assertEqual(s["ServiceInstall"][3][0][1:6],["FASupport","F A Support Service",16,3,1])
        self.assertEqual(s["ServiceControl"][3][0][1:3],["FASupport",160])
    def test_identity_and_scope(self):
        s,_=self.model()
        self.assertIn(["FaInstallDir","ProgramFiles64Folder","FASupport"],s["Directory"][3])
        self.assertTrue(all(r[1]==2 for r in s["Registry"][3]))
        self.assertNotIn("Shortcut",s)
        self.assertNotIn("Upgrade",s)
    def test_reject_admission(self):
        self.m["install_admission"]=True
        with self.assertRaises(ValueError):self.model()
    def test_reject_foreign_mode(self):
        self.m["package_mode"]="RELEASE"
        with self.assertRaises(ValueError):self.model()
    def test_missing_main(self):
        self.m["files"][0]["path"]="foreign.exe";self.paths=["foreign.exe"]
        with self.assertRaises(ValueError):self.model()
