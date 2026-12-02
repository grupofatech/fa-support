import hashlib
import tempfile
import unittest
from pathlib import Path
from audit_portable_blob import manifest_inventory
from verify_portable_tree import verify_tree

def row(path,data=b"inert test bytes"):
    return {"path":path,"size":len(data),"sha256":hashlib.sha256(data).hexdigest()}

class PortableTreeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.content=b"inert test bytes"
        self.m={"distribution_admission":False,"files":[row("FASupport.exe"),row("data/item.txt")]}
        (self.root/"FASupport.exe").write_bytes(self.content)
        (self.root/"data").mkdir()
        (self.root/"data/item.txt").write_bytes(self.content)
    def test_exact_tree(self):
        self.assertEqual(verify_tree(self.root,self.m)["files"],2)
    def test_missing(self):
        (self.root/"data/item.txt").unlink()
        with self.assertRaises(ValueError):verify_tree(self.root,self.m)
    def test_extra_file(self):
        (self.root/"extra.txt").write_text("inert",encoding="utf-8")
        with self.assertRaises(ValueError):verify_tree(self.root,self.m)
    def test_extra_directory(self):
        (self.root/"extra").mkdir()
        with self.assertRaises(ValueError):verify_tree(self.root,self.m)
    def test_same_size_wrong_digest(self):
        (self.root/"data/item.txt").write_bytes(b"x"*len(self.content))
        with self.assertRaises(ValueError):verify_tree(self.root,self.m)
    def test_size_mismatch(self):
        (self.root/"data/item.txt").write_bytes(b"x")
        with self.assertRaises(ValueError):verify_tree(self.root,self.m)
    def test_file_directory_collision(self):
        self.m["files"].append(row("DATA"))
        with self.assertRaisesRegex(ValueError,"namespace collision"):manifest_inventory(self.m)
    def test_directory_case_collision(self):
        self.m["files"].append(row("Data/other.txt"))
        with self.assertRaisesRegex(ValueError,"case collision"):manifest_inventory(self.m)
    def test_reserved_name_with_space(self):
        self.m["files"].append(row("data/NUL .txt"))
        with self.assertRaises(ValueError):manifest_inventory(self.m)
    def test_entry_absent(self):
        self.m["files"].pop(0)
        with self.assertRaisesRegex(ValueError,"entry point"):manifest_inventory(self.m)
    def test_install_admitted_rejected(self):
        self.m["install_admission"]=True
        with self.assertRaises(ValueError):verify_tree(self.root,self.m)
