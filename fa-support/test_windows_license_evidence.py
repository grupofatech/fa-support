import tempfile
import unittest
from pathlib import Path
from collect_windows_license_evidence import digest, notices, build

class LicenseEvidenceTests(unittest.TestCase):
    def test_notices(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            for name in ("LICENSE", "COPYING.md", "copyright", "NOTICE.txt", "other.txt"):
                (p/name).write_bytes(b"test notice")
            rows=notices(p)
            self.assertEqual({r["name"] for r in rows}, {"LICENSE","COPYING.md","copyright","NOTICE.txt"})
            self.assertTrue(all(r["sha256"]==digest(p/r["name"]) for r in rows))
    def test_missing_notices(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(notices(Path(tmp)), [])
    def test_lock_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"flutter").mkdir()
            (root/"flutter"/"pubspec.lock").write_text("packages:\n  sample:\n    dependency: direct main\n    source: hosted\n    version: 1.0.0\n",encoding="utf-8")
            (root/"pubspec.lock").write_text("different",encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"Flutter lockfile differs"):
                build(root,root,root,root,root,root)
