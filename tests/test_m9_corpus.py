"""M9 corpus regression tests.

Lock in the *independently reviewed expected* outcome per M9 fixture. Tests
assert actual analyzer behavior matches tests/expected-results-m9.json
expected_* values. Observed_* values are historical record only.

Analyzer source (src/nodemedic/) is intentionally unchanged during M9.
"""
import contextlib
import io
import json
import unittest
from pathlib import Path

from nodemedic.cli import main

BASE = Path("tests/fixtures/m9")
EXPECTED_RESULTS_PATH = Path("tests/expected-results-m9.json")

with open(EXPECTED_RESULTS_PATH, encoding="utf-8") as _fh:
    EXPECTED_RESULTS = json.load(_fh)


def _run_check(fixture_path: Path):
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        code = main(["check", str(fixture_path), "--format", "json"])
    return code, json.loads(stdout.getvalue())


def _status_for_exit_code(exit_code: int) -> str:
    if exit_code == 3:
        return "failed"
    return "completed"


class TestM9Corpus(unittest.TestCase):
    """One test per M9 fixture, asserting expected (independently reviewed) outcomes."""

    def _assert_fixture(self, entry: dict):
        path = Path(entry["file"])
        self.assertTrue(path.exists(), f"fixture missing: {path}")
        before = path.read_bytes()
        code, payload = _run_check(path)
        after = path.read_bytes()
        self.assertEqual(before, after, f"input file modified: {path}")

        # Assert against independently reviewed expected outcomes, not observed history.
        self.assertEqual(code, entry["expected_exit_code"])
        self.assertEqual(payload["analysis_status"], _status_for_exit_code(code))

        observed_codes = {d["code"] for d in payload.get("diagnostics", [])}
        self.assertEqual(observed_codes, set(entry["expected_diagnostic_codes"]))

        has_error = entry["expected_analysis_error"] is not None
        self.assertEqual(("analysis_error" in payload and payload["analysis_error"] is not None), has_error)

        # Review evidence must be present on every entry.
        self.assertEqual(entry["review_status"], "independently_reviewed")
        self.assertIsInstance(entry["reviewed_by"], str)
        self.assertIsInstance(entry["review_date"], str)

    def test_m9_01_clean_workflow(self):
        self._assert_fixture(EXPECTED_RESULTS[0])

    def test_m9_02_warning_link(self):
        self._assert_fixture(EXPECTED_RESULTS[1])

    def test_m9_03_missing_node(self):
        self._assert_fixture(EXPECTED_RESULTS[2])

    def test_m9_04_api_prompt(self):
        self._assert_fixture(EXPECTED_RESULTS[3])

    def test_m9_05_nested_subgraph(self):
        self._assert_fixture(EXPECTED_RESULTS[4])

    def test_m9_06_large_workflow(self):
        self._assert_fixture(EXPECTED_RESULTS[5])

    def test_scan_m9_directory(self):
        from nodemedic.cli import main as scan_main

        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = scan_main(["scan", str(BASE), "--format", "json"])
        payload = json.loads(stdout.getvalue())

        # Worst-case exit code across fixtures: m9-04 exits 3, so batch exits 3.
        self.assertEqual(code, 3)
        self.assertEqual(payload["batch_status"], "completed")

        # Directory contains exactly 6 workflow fixtures (expected-results-m9.json
        # lives outside this directory so scan sees only actual workflow JSON files).
        self.assertEqual(payload["summary"]["total_files"], 6)

        files = {Path(f["file"]).name: f for f in payload["files"]}
        expected_exit = {
            "m9-01-clean-workflow.json": 0,
            "m9-02-warning-link.json": 0,
            "m9-03-missing-node.json": 1,
            "m9-04-api-prompt.json": 3,
            "m9-05-nested-subgraph.json": 0,
            "m9-06-large-workflow.json": 0,
        }
        for name, ec in expected_exit.items():
            self.assertEqual(files[name]["exit_code"], ec, f"unexpected exit for {name}")


if __name__ == "__main__":
    unittest.main()
