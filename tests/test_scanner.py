import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from nodemedic import scanner

from nodemedic.scanner import scan_directory


class ScannerSymlinkTests(unittest.TestCase):
    def test_nonrecursive_enumeration_stops_at_entry_budget_without_materialising(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for index in range(20):
                (root / f"{index:02}.json").write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            real_scandir = scanner.os.scandir
            yielded = []

            class CountingIterator:
                def __init__(self, path):
                    self.iterator = real_scandir(path)
                def __iter__(self):
                    return self
                def __next__(self):
                    item = next(self.iterator)
                    yielded.append(item.name)
                    return item
                def close(self):
                    self.iterator.close()

            with patch.object(scanner, "MAX_SCAN_ENTRIES", 2), patch.object(
                scanner.os, "scandir", side_effect=lambda path: CountingIterator(path)
            ), patch.object(scanner.os, "walk", side_effect=AssertionError("os.walk must not be used")):
                results = scan_directory(str(root), recursive=False)
            self.assertEqual(len(yielded), 3)
            self.assertEqual(results[0].analysis_error["type"], "scan_limit")

    def test_recursive_enumeration_is_incremental_and_bounded(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for index in range(20):
                (root / f"{index:02}.json").write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            real_scandir = scanner.os.scandir
            yielded = []

            class CountingIterator:
                def __init__(self, path):
                    self.iterator = real_scandir(path)
                def __iter__(self):
                    return self
                def __next__(self):
                    item = next(self.iterator)
                    yielded.append(item.name)
                    return item
                def close(self):
                    self.iterator.close()

            with patch.object(scanner, "MAX_SCAN_ENTRIES", 2), patch.object(
                scanner.os, "scandir", side_effect=lambda path: CountingIterator(path)
            ), patch.object(scanner.os, "walk", side_effect=AssertionError("os.walk must not be used")):
                results = scan_directory(str(root), recursive=True)
            self.assertEqual(len(yielded), 3)
            self.assertEqual(results[0].analysis_error["type"], "scan_limit")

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

    def test_permission_error_is_classified_without_message_parsing(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(scanner.os, "scandir", side_effect=PermissionError("denied")):
                results = scan_directory(directory)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].analysis_error["type"], "permission")

    def test_scan_file_count_limit_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "a.json").write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            (root / "b.json").write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            with patch.object(scanner, "MAX_SCAN_FILES", 1):
                results = scan_directory(str(root))
        self.assertTrue(any(result.analysis_error and result.analysis_error["type"] == "scan_limit" for result in results))

    def test_recursive_scan_depth_limit_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "child").mkdir()
            with patch.object(scanner, "MAX_SCAN_DEPTH", 0):
                results = scan_directory(str(root), recursive=True)
        self.assertEqual(results[0].analysis_error["type"], "scan_limit")

    def test_batch_time_limit_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(scanner, "MAX_SCAN_SECONDS", -1):
                results = scan_directory(directory, recursive=True)
        self.assertEqual(results[0].analysis_error["type"], "scan_limit")

    def test_incomplete_enumeration_refuses_existing_output_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            discovered = root / "a.json"
            undiscovered_output = root / "z.json"
            discovered.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            undiscovered_output.write_text("preserve input", encoding="utf-8")
            with patch.object(
                scanner,
                "_enumerate_json_paths",
                return_value=([discovered], "scan limit reached", "scan_limit"),
            ), patch.object(scanner, "load_workflow") as load_workflow:
                results = scan_directory(str(root), output_path=undiscovered_output)
            self.assertTrue(any(
                result.analysis_error
                and result.analysis_error.get("type") == "output_path_error"
                for result in results
            ))
            load_workflow.assert_not_called()
            self.assertEqual(undiscovered_output.read_text(encoding="utf-8"), "preserve input")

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
