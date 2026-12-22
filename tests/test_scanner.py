import tempfile
import unittest
from pathlib import Path

from nodemedic.scanner import scan_directory


class ScannerSymlinkTests(unittest.TestCase):
    def test_recursive_scan_does_not_traverse_symlinked_directories(self):
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as outside:
            root_path = Path(root)
            outside_path = Path(outside)
            (outside_path / "outside.json").write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            try:
                (root_path / "linked-dir").symlink_to(outside_path, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("directory symlink creation is unavailable on this runner")
            self.assertEqual(scan_directory(str(root_path), recursive=True), [])

    def test_recursive_scan_does_not_follow_symlinked_json_files(self):
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as outside:
            root_path = Path(root)
            outside_path = Path(outside)
            (outside_path / "outside.json").write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            try:
                (root_path / "linked.json").symlink_to(outside_path / "outside.json")
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation is unavailable on this runner")
            results = scan_directory(str(root_path), recursive=True)
            self.assertEqual(results, [])


if __name__ == "__main__":
    unittest.main()
