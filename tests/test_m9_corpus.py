"""M9 corpus regression tests.

Lock in the *observed* analyzer behavior per M9 fixture as a baseline so future
analyzer changes are detected as regressions. Tests assert observed values from
tests/fixtures/workflows/m9/expected-results.json, not expected-correct values.
Gaps between observed and expected-correct are tracked in docs/m9-findings.md.

Analyzer source (src/nodemedic/) is intentionally unchanged during M9.
"""
import contextlib
import io
import json
import unittest
from pathlib import Path

from nodemedic.cli import main

BASE = Path("tests/fixtures/m9")
EXPECTED_RESULTS_PATH = BASE / "expected-results.json"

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
    """One test per M9 fixture, asserting observed analyzer behavior."""

    def _assert_fixture(self, entry: dict):
        path = Path(entry["file"])
        self.assertTrue(path.exists(), f"fixture missing: {path}")
        before = path.read_bytes()
        code, payload = _run_check(path)
        after = path.read_bytes()
        self.assertEqual(before, after, f"input file modified: {path}")

        self.assertEqual(code, entry["observed_exit_code"])
        self.assertEqual(payload["analysis_status"], _status_for_exit_code(code))

        observed_codes = {d["code"] for d in payload.get("diagnostics", [])}
        self.assertEqual(observed_codes, set(entry["observed_diagnostic_codes"]))

        has_error = entry["observed_analysis_error"] is not None
        self.assertEqual(("analysis_error" in payload and payload["analysis_error"] is not None), has_error)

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

        files = {Path(f["file"]).name: f for f in payload["files"]}
        # Directory contains 6 workflow fixtures + expected-results.json (7 JSON files total).
        # expected-results.json is not a workflow, so it surfaces as an input error (exit 3),
        # consistent with batch exit code 3.
        self.assertEqual(payload["summary"]["total_files"], 7)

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
