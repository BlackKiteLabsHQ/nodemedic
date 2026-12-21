"""M9 corpus regression tests.

The baseline is maintainer-authored and is not an independent accuracy
assessment. Assertions compare exact stable diagnostic fields rather than
only codes or counts. Analyzer source (src/nodemedic/) remains frozen.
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
DIAGNOSTIC_FIELDS = (
    "code", "severity", "title", "message", "json_path", "node_id", "link_id"
)

with open(EXPECTED_RESULTS_PATH, encoding="utf-8") as _fh:
    EXPECTED_RESULTS = json.load(_fh)


def _run_check(fixture_path: Path):
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        code = main(["check", str(fixture_path), "--format", "json"])
    return code, json.loads(stdout.getvalue())


def _validate_baseline_schema(entry: dict):
    """Validate the complete expected-result contract before running a fixture."""
    required_strings = (
        "fixture_id", "file", "category", "disposition", "rationale",
        "review_status", "expected_workflow_status",
    )
    for field in required_strings:
        assert field in entry, f"missing required field: {field}"
        assert isinstance(entry[field], str), f"{field} must be str"

    exit_code = entry.get("expected_exit_code")
    assert isinstance(exit_code, int) and not isinstance(exit_code, bool), (
        "expected_exit_code must be an integer (not bool)"
    )
    assert exit_code in (0, 1, 3), f"unsupported expected exit code: {exit_code}"
    assert entry["expected_workflow_status"] in ("clean", "issues_found", "not_analyzed")
    assert entry["disposition"] in ("matches", "mismatch", "indeterminate")

    codes = entry.get("expected_diagnostic_codes")
    assert isinstance(codes, list), "expected_diagnostic_codes must be a list"
    assert all(isinstance(code, str) for code in codes), "diagnostic codes must be strings"

    diagnostics = entry.get("expected_diagnostics")
    assert isinstance(diagnostics, list), "expected_diagnostics must be a list"
    for index, diagnostic in enumerate(diagnostics):
        assert isinstance(diagnostic, dict), f"expected_diagnostics[{index}] must be an object"
        for field in DIAGNOSTIC_FIELDS:
            assert field in diagnostic, f"expected_diagnostics[{index}] missing {field}"
        for field in ("code", "severity", "title", "message"):
            assert isinstance(diagnostic[field], str), (
                f"expected_diagnostics[{index}].{field} must be a string"
            )
        for field in ("json_path",):
            assert diagnostic[field] is None or isinstance(diagnostic[field], str), (
                f"expected_diagnostics[{index}].{field} must be str or None"
            )
        for field in ("node_id", "link_id"):
            value = diagnostic[field]
            assert value is None or (
                isinstance(value, (str, int)) and not isinstance(value, bool)
            ), f"expected_diagnostics[{index}].{field} must be str, int or None"

    assert [item["code"] for item in diagnostics] == codes, (
        "expected_diagnostic_codes must exactly match ordered expected_diagnostics codes"
    )

    expected_error = entry.get("expected_analysis_error")
    assert "expected_analysis_error" in entry, "expected_analysis_error is required"
    assert expected_error is None or isinstance(expected_error, dict), (
        "expected_analysis_error must be an object or None"
    )
    if expected_error is not None:
        for field in ("type", "message", "file"):
            assert isinstance(expected_error.get(field), str), (
                f"expected_analysis_error.{field} must be a string"
            )

    assert entry["review_status"] == "maintainer_authored"
    assert entry.get("independent_reviewer") == "pending"
    assert "reviewed_by" not in entry
    assert "review_date" not in entry


class TestM9Corpus(unittest.TestCase):
    """Exact regression assertions for each maintainer-authored fixture."""

    def _assert_fixture(self, entry: dict):
        _validate_baseline_schema(entry)
        path = Path(entry["file"])
        self.assertTrue(path.exists(), f"fixture missing: {path}")

        before = path.read_bytes()
        code, payload = _run_check(path)
        self.assertEqual(before, path.read_bytes(), f"input file modified: {path}")

        self.assertEqual(code, entry["expected_exit_code"])
        self.assertEqual(payload["analysis_status"], "completed")
        self.assertEqual(payload["workflow_status"], entry["expected_workflow_status"])
        self.assertIsNone(payload["analysis_error"])

        observed = payload.get("diagnostics", [])
        expected = entry["expected_diagnostics"]
        self.assertEqual(len(observed), len(expected), "diagnostic count mismatch")
        observed_projection = [
            {field: diagnostic.get(field) for field in DIAGNOSTIC_FIELDS}
            for diagnostic in observed
        ]
        self.assertEqual(
            observed_projection,
            expected,
            f"exact diagnostic mismatch for {entry['fixture_id']}",
        )
        self.assertEqual(
            [diagnostic["code"] for diagnostic in observed],
            entry["expected_diagnostic_codes"],
        )

        summary = payload["summary"]
        expected_counts = {
            "total": len(expected),
            "errors": sum(item["severity"] == "error" for item in expected),
            "warnings": sum(item["severity"] == "warning" for item in expected),
            "info": sum(item["severity"] == "info" for item in expected),
        }
        self.assertEqual(summary, expected_counts, "diagnostic summary mismatch")

        expected_error = entry["expected_analysis_error"]
        observed_error = payload["analysis_error"]
        if expected_error is None:
            self.assertIsNone(observed_error)
        else:
            self.assertEqual(
                {key: observed_error.get(key) for key in ("type", "message", "file")},
                expected_error,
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
        self.assertTrue(API_PROMPT_NEGATIVE.exists())
        code, payload = _run_check(API_PROMPT_NEGATIVE)
        self.assertEqual(code, 3)
        self.assertEqual(payload["analysis_status"], "failed")
        self.assertEqual(payload["workflow_status"], "not_analyzed")
        self.assertEqual(payload["diagnostics"], [])
        self.assertEqual(
            payload["analysis_error"],
            {
                "type": "input_error",
                "message": "Not a supported ComfyUI UI workflow: expected a top-level 'nodes' array.",
                "file": str(API_PROMPT_NEGATIVE),
            },
        )

    def test_scan_m9_directory(self):
        from nodemedic.cli import main as scan_main

        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = scan_main(["scan", str(BASE), "--format", "json"])
        payload = json.loads(stdout.getvalue())

        self.assertEqual(code, 1)
        self.assertEqual(payload["batch_status"], "completed")
        self.assertEqual(payload["summary"]["total_files"], 6)

        files = {Path(item["file"]).name: item for item in payload["files"]}
        expected_exit = {
            "m9-01-clean-workflow.json": 0,
            "m9-02-warning-link.json": 0,
            "m9-03-missing-node.json": 1,
            "m9-05-nested-subgraph.json": 0,
            "m9-06-large-workflow.json": 0,
            "m9-07-clean-multi-link.json": 0,
        }
        self.assertEqual(set(files), set(expected_exit))
        for name, expected_code in expected_exit.items():
            self.assertEqual(files[name]["exit_code"], expected_code, name)


if __name__ == "__main__":
    unittest.main()
