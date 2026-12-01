import tempfile
import unittest
from pathlib import Path
from inventory_dependencies import flutter, cargo, LOCKS

class InventoryTests(unittest.TestCase):
    def test_flutter_pins(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"pubspec.lock"
            p.write_text('packages:\n  demo:\n    dependency: transitive\n    description:\n      sha256: abc\n    source: hosted\n    version: "1.2.3"\nsdks:\n',encoding="utf-8")
            self.assertEqual(flutter(p),[dict(name="demo",dependency="transitive",source="hosted",version="1.2.3",sha256="abc")])
    def test_flutter_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"pubspec.lock"
            p.write_text("packages:\n  demo:\n    source: hosted\n",encoding="utf-8")
            with self.assertRaises(ValueError): flutter(p)
    def test_cargo_deduplication(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in LOCKS:
                p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
                p.write_text('[[package]]\nname="demo"\nversion="1.0.0"\n',encoding="utf-8")
            result=cargo(root)
            self.assertEqual(len(result),1)
            self.assertEqual(result[0]["manifests"],list(LOCKS))
            self.assertIsNone(result[0]["license"])
    def test_cargo_checksum_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for i,name in enumerate(LOCKS):
                p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
                p.write_text(f'[[package]]\nname="demo"\nversion="1.0.0"\nchecksum="{i}"\n',encoding="utf-8")
            with self.assertRaises(ValueError): cargo(root)

if __name__=="__main__":
    unittest.main()
