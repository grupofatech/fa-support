import tempfile
import unittest
from pathlib import Path
from generate_installer_identity import load_identity, render_assembly

HEADER = Path(__file__).with_name("windows-release.h")

class IdentityTests(unittest.TestCase):
    def test_current_identity(self):
        actual = load_identity(HEADER)
        self.assertEqual(actual["ProductName"], "F A Support")
        self.assertEqual(actual["Manufacturer"], "F A Tecnologia")
        version = actual["ProductVersion"]
        output = render_assembly(actual)
        self.assertIn(f'AssemblyVersion("{version}.0")', output)
        self.assertIn(f'AssemblyFileVersion("{version}.0")', output)
        self.assertIn(f'AssemblyInformationalVersion("{version}")', output)

    def reject(self, transform):
        with tempfile.TemporaryDirectory() as folder:
            header = Path(folder) / "identity.h"
            header.write_text(transform(HEADER.read_text(encoding="utf-8")), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_identity(header)

    def test_duplicate(self):
        self.reject(lambda s: s + '\n#define FA_SUPPORT_VERSION_MAJOR 0\n')

    def test_missing(self):
        self.reject(lambda s: '\n'.join(l for l in s.splitlines() if 'FA_SUPPORT_COMPANY' not in l))

    def test_range(self):
        import re
        self.reject(lambda s: re.sub(r'FA_SUPPORT_VERSION_MAJOR [0-9]+', 'FA_SUPPORT_VERSION_MAJOR 256', s))

    def test_inconsistent(self):
        import re
        self.reject(lambda s: re.sub(r'FA_SUPPORT_VERSION_STRING ".*?"', 'FA_SUPPORT_VERSION_STRING "999.999.999"', s))

    def test_unsafe_string(self):
        import re
        self.reject(lambda s: re.sub(r'FA_SUPPORT_COMPANY ".*?"', 'FA_SUPPORT_COMPANY "bad;value"', s))

if __name__ == "__main__":
    unittest.main()
