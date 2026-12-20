"""M9 corpus regression tests.

Lock in the *maintainer-authored expected* outcome per M9 fixture. Tests
assert actual analyzer behavior matches tests/expected-results-m9.json
expected_* values. Observed_* values are historical record only.

Analyzer source (src/nodemedic/) is intentionally unchanged during M9.

Review-status contract: every entry in tests/expected-results-m9.json must
carry review_status == "maintainer_authored" and independent_reviewer ==
"pending". Entries claiming "independently_reviewed" are rejected because
no independent review has occurred. This test guards against contradictory
review metadata being reintroduced.
"""
import contextlib
import io
import json
import unittest
from pathlib import Path

from nodemedic.cli import main

BASE = Path("tests/fixtures/m9")
EXPECTED_RESULTS_PATH = Path("tests/expected-results-m9.json")
API_PROMPT_NEGATIVE = Path("tests/fixtures/workflows/unsupported/api_format.json")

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


def _validate_baseline_schema(entry: dict):
    """Assert every required expected-result field is present and correctly typed."""
    required_str = ["fixture_id", "file", "category", "disposition", "rationale", "review_status"]
    required_int = ["expected_exit_code"]
    required_nullable_list = ["expected_diagnostic_codes"]
    required_nullable_dict = ["expected_analysis_error"]

    for field in required_str:
        assert field in entry, f"missing required field: {field}"
        assert isinstance(entry[field], str), f"field {field} must be str, got {type(entry[field])}"
    for field in required_int:
        assert field in entry, f"missing required field: {field}"
        assert isinstance(entry[field], int), f"field {field} must be int, got {type(entry[field])}"
    for field in required_nullable_list:
        assert field in entry, f"missing required field: {field}"
        val = entry[field]
        assert val is None or isinstance(val, list), f"field {field} must be list or None, got {type(val)}"
    for field in required_nullable_dict:
        assert field in entry, f"missing required field: {field}"
        val = entry[field]
        assert val is None or isinstance(val, dict), f"field {field} must be dict or None, got {type(val)}"

    # Disposition must be a valid value.
    assert entry["disposition"] in ("matches", "mismatch", "indeterminate"), (
        f"invalid disposition: {entry['disposition']}"
    )

    # Review-status contract: maintainer_authored, independent_reviewer pending.
    assert entry["review_status"] == "maintainer_authored", (
        f"unexpected review_status: {entry['review_status']}"
    )
    assert entry.get("independent_reviewer") == "pending", (
        f"independent_reviewer must be 'pending', got: {entry.get('independent_reviewer')}"
    )

    # No invented reviewer, approval, date or sign-off.
    assert "reviewed_by" not in entry, "reviewed_by must not be present (no invented reviewer)"
    assert "review_date" not in entry, "review_date must not be present (no invented date)"


def _validate_diagnostic_entry(diag: dict):
    """Assert each diagnostic entry has required fields and types."""
    assert "code" in diag, "diagnostic missing 'code'"
    assert isinstance(diag["code"], str), f"diagnostic code must be str, got {type(diag['code'])}"
    assert "severity" in diag, "diagnostic missing 'severity'"
    assert isinstance(diag["severity"], str), f"diagnostic severity must be str, got {type(diag['severity'])}"
    assert "message" in diag, "diagnostic missing 'message'"
    assert isinstance(diag["message"], str), f"diagnostic message must be str, got {type(diag['message'])}"


class TestM9Corpus(unittest.TestCase):
    """One test per M9 fixture, asserting expected (maintainer-authored) outcomes."""

    def _assert_fixture(self, entry: dict):
        _validate_baseline_schema(entry)

        path = Path(entry["file"])
        self.assertTrue(path.exists(), f"fixture missing: {path}")
        before = path.read_bytes()
        code, payload = _run_check(path)
        after = path.read_bytes()
        self.assertEqual(before, after, f"input file modified: {path}")

        # Exact exit code.
        self.assertEqual(code, entry["expected_exit_code"], f"exit code mismatch for {entry['fixture_id']}")

        # Analysis status.
        self.assertEqual(payload["analysis_status"], _status_for_exit_code(code))

        # Diagnostic count and codes (ordered list, not set — duplicates matter).
        observed_diagnostics = payload.get("diagnostics", [])
        expected_codes = entry["expected_diagnostic_codes"] or []
        self.assertEqual(
            len(observed_diagnostics),
            len(expected_codes),
            f"diagnostic count mismatch for {entry['fixture_id']}: "
            f"expected {len(expected_codes)}, got {len(observed_diagnostics)}",
        )

        observed_codes = [d["code"] for d in observed_diagnostics]
        self.assertEqual(
            observed_codes,
            expected_codes,
            f"diagnostic codes mismatch for {entry['fixture_id']}: "
            f"expected {expected_codes}, got {observed_codes}",
        )

        # Each observed diagnostic has required fields.
        for diag in observed_diagnostics:
            _validate_diagnostic_entry(diag)

        # Diagnostic severity matches expected where applicable.
        expected_severities = entry.get("expected_diagnostic_severities")
        if expected_severities is not None:
            observed_severities = [d["severity"] for d in observed_diagnostics]
            self.assertEqual(
                observed_severities,
                expected_severities,
                f"diagnostic severity mismatch for {entry['fixture_id']}: "
                f"expected {expected_severities}, got {observed_severities}",
            )

        # Analysis error type and message.
        expected_error = entry["expected_analysis_error"]
        observed_error = payload.get("analysis_error")
        if expected_error is None:
            self.assertIsNone(
                observed_error,
                f"unexpected analysis error for {entry['fixture_id']}: {observed_error}",
            )
        else:
            self.assertIsNotNone(observed_error, f"missing analysis error for {entry['fixture_id']}")
            self.assertEqual(
                observed_error["type"],
                expected_error["type"],
                f"error type mismatch for {entry['fixture_id']}: "
                f"expected {expected_error['type']}, got {observed_error.get('type')}",
            )
            if "message" in expected_error:
                self.assertEqual(
                    observed_error["message"],
                    expected_error["message"],
                    f"error message mismatch for {entry['fixture_id']}",
                )

    def test_m9_01_clean_workflow(self):
        self._assert_fixture(EXPECTED_RESULTS[0])

    def test_m9_02_warning_link(self):
        self._assert_fixture(EXPECTED_RESULTS[1])

    def test_m9_03_missing_node(self):
        self._assert_fixture(EXPECTED_RESULTS[2])

    def test_m9_05_nested_subgraph(self):
        self._assert_fixture(EXPECTED_RESULTS[3])

    def test_m9_06_large_workflow(self):
        self._assert_fixture(EXPECTED_RESULTS[4])

    def test_m9_07_clean_multi_link(self):
        self._assert_fixture(EXPECTED_RESULTS[5])

    def test_api_prompt_negative_input(self):
        """API prompt JSON is rejected as a non-saved-UI-workflow input error."""
        self.assertTrue(API_PROMPT_NEGATIVE.exists(), f"negative fixture missing: {API_PROMPT_NEGATIVE}")
        code, payload = _run_check(API_PROMPT_NEGATIVE)
        self.assertEqual(code, 3, "API prompt JSON must exit 3")
        self.assertEqual(payload["analysis_status"], "failed")
        self.assertIsNotNone(payload.get("analysis_error"), "API prompt JSON must produce an analysis error")
        self.assertEqual(payload["analysis_error"]["type"], "input_error")
        observed_codes = [d["code"] for d in payload.get("diagnostics", [])]
        self.assertEqual(observed_codes, [], "API prompt JSON must produce zero diagnostics")

    def test_scan_m9_directory(self):
        from nodemedic.cli import main as scan_main

        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = scan_main(["scan", str(BASE), "--format", "json"])
        payload = json.loads(stdout.getvalue())

        # Worst-case exit code across fixtures: m9-03 exits 1, so batch exits 1.
        self.assertEqual(code, 1)
        self.assertEqual(payload["batch_status"], "completed")

        # Directory contains exactly 6 workflow fixtures (m9-04 API prompt JSON
        # was removed from the corpus; expected-results-m9.json lives outside
        # this directory so scan sees only actual workflow JSON files).
        self.assertEqual(payload["summary"]["total_files"], 6)

        files = {Path(f["file"]).name: f for f in payload["files"]}
        expected_exit = {
            "m9-01-clean-workflow.json": 0,
            "m9-02-warning-link.json": 0,
            "m9-03-missing-node.json": 1,
            "m9-05-nested-subgraph.json": 0,
            "m9-06-large-workflow.json": 0,
            "m9-07-clean-multi-link.json": 0,
        }
        for name, ec in expected_exit.items():
            self.assertEqual(files[name]["exit_code"], ec, f"unexpected exit for {name}")


if __name__ == "__main__":
    unittest.main()
