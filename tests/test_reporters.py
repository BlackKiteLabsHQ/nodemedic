import json
import unittest

from nodemedic.models import Diagnostic, Severity
from nodemedic.reporters import terminal, json_report
from nodemedic.reporters.json_report import SCHEMA_VERSION


def _make_diagnostic(code="NM101", severity="error", title="Invalid node entry",
                     message="Node entry at index 0 is not an object.",
                     file_path="workflow.json", json_path="$.nodes[0]", node_id=1,
                     link_id=None, remediation="Replace the entry with a valid node object.",
                     details=None):
    return Diagnostic(
        code, Severity[severity.upper()], title, message, file_path,
        json_path, node_id, link_id, remediation, details or {},
    )


class TerminalReporterTests(unittest.TestCase):
    def test_clean_workflow_produces_no_issues_message(self):
        result = terminal.render([])
        self.assertEqual(result, "No workflow issues detected.")

    def test_single_error_diagnostic_rendered(self):
        result = terminal.render([_make_diagnostic()])
        self.assertIn("ERROR", result)
        self.assertIn("NM101", result)
        self.assertIn("workflow.json", result)
        self.assertIn("$.nodes[0]", result)
        self.assertIn("Invalid node entry", result)
        self.assertIn("Replace the entry", result)

    def test_warning_diagnostic_rendered(self):
        result = terminal.render([_make_diagnostic(code="NM202", severity="warning")])
        self.assertIn("WARNING", result)
        self.assertIn("NM202", result)

    def test_multiple_diagnostics_rendered(self):
        result = terminal.render([
            _make_diagnostic(code="NM101"),
            _make_diagnostic(code="NM301"),
        ])
        self.assertIn("NM101", result)
        self.assertIn("NM301", result)

    def test_analysis_error_rendered_with_file(self):
        result = terminal.render(
            [],
            analysis_error={"type": "input_error", "message": "Invalid JSON", "file": "bad.json"},
        )
        self.assertIn("Analysis failed", result)
        self.assertIn("bad.json", result)
        self.assertIn("Invalid JSON", result)

    def test_terminal_output_escapes_control_and_ansi_sequences(self):
        diagnostic = _make_diagnostic(
            message="untrusted" + chr(27) + "[31mred" + chr(27) + "[0m" + chr(10) + "next",
            file_path="workflow" + chr(27) + "[2J.json",
            remediation="fix" + chr(0x9B) + "2J",
        )
        rendered = terminal.render([diagnostic])
        self.assertNotIn(chr(27), rendered)
        self.assertNotIn(chr(0x9B), rendered)
        self.assertIn(r"\x1b", rendered)
        self.assertIn(r"\x9b", rendered)
        self.assertIn(r"\x0a", rendered)

    def test_analysis_error_escapes_terminal_control_characters(self):
        rendered = terminal.render([], analysis_error={
            "type": "input_error",
            "message": "bad" + chr(27) + "[31mjson",
            "file": "bad" + chr(27) + "[0m.json",
        })
        self.assertNotIn(chr(27), rendered)
        self.assertIn(r"\x1b", rendered)

    def test_analysis_error_rendered_without_file(self):
        result = terminal.render(
            [],
            analysis_error={"type": "input_error", "message": "Invalid JSON"},
        )
        self.assertIn("Analysis failed", result)
        self.assertIn("Invalid JSON", result)


class JSONReporterTests(unittest.TestCase):
    def test_clean_workflow_json_schema(self):
        result = json_report.render([])
        payload = json.loads(result)
        self.assertEqual(payload["schema_version"], "1.0")
        self.assertEqual(payload["analysis_status"], "completed")
        self.assertEqual(payload["workflow_status"], "clean")
        self.assertIsNone(payload["analysis_error"])
        self.assertEqual(payload["diagnostics"], [])
        self.assertEqual(payload["summary"], {"total": 0, "errors": 0, "warnings": 0, "info": 0})

    def test_workflow_with_errors_json_schema(self):
        result = json_report.render([_make_diagnostic(severity="error")])
        payload = json.loads(result)
        self.assertEqual(payload["analysis_status"], "completed")
        self.assertEqual(payload["workflow_status"], "issues_found")
        self.assertIsNone(payload["analysis_error"])
        self.assertEqual(len(payload["diagnostics"]), 1)
        self.assertEqual(payload["summary"]["total"], 1)
        self.assertEqual(payload["summary"]["errors"], 1)
        self.assertEqual(payload["summary"]["warnings"], 0)
        self.assertEqual(payload["summary"]["info"], 0)

    def test_findings_totals_and_context(self):
        items = [
            _make_diagnostic(code="NM101", severity="error", json_path="$.nodes"),
            _make_diagnostic(code="NM202", severity="warning"),
            _make_diagnostic(code="NM501", severity="info"),
        ]
        payload = json.loads(json_report.render(items))
        self.assertEqual(payload["workflow_status"], "issues_found")
        self.assertEqual(payload["summary"], {"total": 3, "errors": 1, "warnings": 1, "info": 1})
        self.assertEqual(payload["diagnostics"][0]["json_path"], "$.nodes")
        self.assertEqual(payload["diagnostics"][0]["remediation"],
                         "Replace the entry with a valid node object.")

    def test_warning_only_report_is_not_mislabeled_clean(self):
        result = json_report.render([_make_diagnostic(code="NM202", severity="warning")])
        payload = json.loads(result)
        self.assertEqual(payload["analysis_status"], "completed")
        self.assertEqual(payload["workflow_status"], "issues_found")
        self.assertEqual(payload["summary"]["errors"], 0)
        self.assertEqual(payload["summary"]["warnings"], 1)

    def test_analysis_failure_json_schema(self):
        error = {"type": "input_error", "message": "Invalid JSON", "file": "bad.json"}
        result = json_report.render([], analysis_error=error)
        payload = json.loads(result)
        self.assertEqual(payload["schema_version"], "1.0")
        self.assertEqual(payload["analysis_status"], "failed")
        self.assertEqual(payload["workflow_status"], "not_analyzed")
        self.assertEqual(payload["analysis_error"], error)
        self.assertEqual(payload["diagnostics"], [])
        self.assertEqual(payload["summary"], {"total": 0, "errors": 0, "warnings": 0, "info": 0})

    def test_large_report_serializes_all_findings(self):
        items = [_make_diagnostic(code="NM301", json_path=f"$.links[{i}]") for i in range(1500)]
        payload = json.loads(json_report.render(items))
        self.assertEqual(len(payload["diagnostics"]), 1500)
        self.assertEqual(payload["summary"]["errors"], 1500)

    def test_json_output_has_all_top_level_keys(self):
        result = json_report.render([_make_diagnostic()])
        payload = json.loads(result)
        for key in ("schema_version", "analysis_status", "workflow_status",
                    "analysis_error", "diagnostics", "summary"):
            self.assertIn(key, payload, f"missing top-level key: {key}")

    def test_json_diagnostic_object_has_all_fields(self):
        result = json_report.render([_make_diagnostic()])
        payload = json.loads(result)
        diag = payload["diagnostics"][0]
        for key in ("code", "severity", "title", "message", "file", "json_path",
                    "node_id", "link_id", "remediation", "details"):
            self.assertIn(key, diag, f"missing diagnostic field: {key}")

    def test_json_output_is_deterministic(self):
        d = _make_diagnostic()
        first = json_report.render([d])
        second = json_report.render([d])
        self.assertEqual(first, second)

    def test_schema_version_is_stable(self):
        result = json_report.render([_make_diagnostic()])
        payload = json.loads(result)
        self.assertEqual(payload["schema_version"], SCHEMA_VERSION)

    def test_terminal_and_json_consistency_for_clean_workflow(self):
        terminal_result = terminal.render([])
        json_result = json_report.render([])
        payload = json.loads(json_result)
        self.assertIn("No workflow issues detected", terminal_result)
        self.assertEqual(payload["analysis_status"], "completed")
        self.assertEqual(payload["workflow_status"], "clean")

    def test_terminal_and_json_consistency_for_error_diagnostic(self):
        d = _make_diagnostic()
        terminal_result = terminal.render([d])
        json_result = json_report.render([d])
        payload = json.loads(json_result)
        self.assertIn(d.code, terminal_result)
        self.assertIn(d.message, terminal_result)
        self.assertEqual(payload["diagnostics"][0]["code"], d.code)
        self.assertEqual(payload["diagnostics"][0]["message"], d.message)
        self.assertEqual(payload["diagnostics"][0]["severity"], d.severity.value)

    def test_terminal_and_json_consistency_for_analysis_failure(self):
        error = {"type": "input_error", "message": "Invalid JSON", "file": "bad.json"}
        terminal_result = terminal.render([], analysis_error=error)
        json_result = json_report.render([], analysis_error=error)
        payload = json.loads(json_result)
        self.assertIn("Analysis failed", terminal_result)
        self.assertIn("Invalid JSON", terminal_result)
        self.assertEqual(payload["analysis_status"], "failed")
        self.assertEqual(payload["analysis_error"], error)


if __name__ == "__main__":
    unittest.main()
