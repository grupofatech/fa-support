import unittest
from verify_native_inventory import EXPECTED, FEATURES, verify_status

def fixture():
    blocks = []
    for name, (version, port) in EXPECTED.items():
        blocks.append(f"Package: {name}\nVersion: {version}\nPort-Version: {port}\nArchitecture: x64-windows-static\nStatus: install ok installed")
    for feature in sorted(FEATURES):
        blocks.append(f"Package: ffmpeg\nFeature: {feature}\nArchitecture: x64-windows-static\nStatus: install ok installed")
    return "\n\n".join(blocks)

class NativeInventoryTests(unittest.TestCase):
    def test_match(self):
        self.assertEqual(verify_status(fixture())[0], EXPECTED)
    def test_wrong_version(self):
        with self.assertRaises(ValueError):
            verify_status(fixture().replace("Version: 1.4.35", "Version: 2.0"))
    def test_missing_feature(self):
        with self.assertRaises(ValueError):
            verify_status(fixture().replace("Feature: qsv", "Feature: other"))
    def test_wrong_architecture(self):
        with self.assertRaises(ValueError):
            verify_status(fixture().replace("Architecture: x64-windows-static", "Architecture: x86-windows", 1))
    def test_wrong_port_revision(self):
        with self.assertRaises(ValueError):
            verify_status(fixture().replace("Port-Version: 5", "Port-Version: 0"))
