import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from nodemedic import scanner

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

    def test_scan_file_count_limit_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "a.json").write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            (root / "b.json").write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            with patch.object(scanner, "MAX_SCAN_FILES", 1):
                results = scan_directory(str(root))
        self.assertTrue(any(result.analysis_error and result.analysis_error["type"] == "scan_limit_error" for result in results))

    def test_recursive_scan_depth_limit_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "child").mkdir()
            with patch.object(scanner, "MAX_SCAN_DEPTH", 0):
                results = scan_directory(str(root), recursive=True)
        self.assertEqual(results[0].analysis_error["type"], "scan_limit_error")

    def test_batch_time_limit_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(scanner, "MAX_SCAN_SECONDS", -1):
                results = scan_directory(directory, recursive=True)
        self.assertEqual(results[0].analysis_error["type"], "scan_limit_error")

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
