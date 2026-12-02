import hashlib
import unittest
from audit_portable_blob import audit, normalize

try:
    import brotli
except ImportError:
    brotli=None

class PortablePathTests(unittest.TestCase):
    def test_legacy_path(self):
        self.assertEqual(normalize(".\\Data\\sample.txt"),"data/sample.txt")
    def test_unsafe(self):
        for name in ("../file","C:/file","/file","data//file","data/NUL.txt","a:stream","data/file."):
            with self.subTest(name=name),self.assertRaises(ValueError):
                normalize(name)

@unittest.skipIf(brotli is None,"Brotli audit dependency not installed")
class PortableBlobTests(unittest.TestCase):
    def setUp(self):
        self.data=b"engineering only"
        self.m={"distribution_admission":False,"files":[{"path":"FASupport.exe","size":len(self.data),"sha256":hashlib.sha256(self.data).hexdigest()}]}
    def member(self,name="FASupport.exe",data=None):
        data=self.data if data is None else data
        p=name.encode();c=brotli.compress(data)
        return len(p).to_bytes(4,"big")+p+len(c).to_bytes(4,"big")+c+hashlib.md5(data).hexdigest().encode()
    def blob(self,member=None,exe=b"FASupport.exe"):
        return b"rustdesk"+(self.member() if member is None else member)+b"rustdesk"+exe
    def test_valid(self):
        self.assertEqual(audit(self.blob(),self.m)["files"],1)
    def test_duplicate(self):
        with self.assertRaises(ValueError):audit(self.blob(self.member()*2),self.m)
    def test_changed_payload(self):
        with self.assertRaises(ValueError):audit(self.blob(self.member(data=b"different")),self.m)
    def test_truncated(self):
        with self.assertRaises(ValueError):audit(self.blob()[:20],self.m)
    def test_wrong_entry(self):
        with self.assertRaises(ValueError):audit(self.blob(exe=b"other.exe"),self.m)
    def test_admitted_rejected(self):
        self.m["distribution_admission"]=True
        with self.assertRaises(ValueError):audit(self.blob(),self.m)
