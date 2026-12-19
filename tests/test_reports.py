import json
import unittest
from nodemedic.models import Diagnostic, Severity
from nodemedic.reporters import json_report, terminal

def diagnostic(code, severity, path="$"):
    return Diagnostic(code, severity, f"{code} title", f"{code} message", "workflow.json",
                      json_path=path, remediation="Inspect the workflow.")

class JsonReportTests(unittest.TestCase):
    def test_clean_report_schema(self):
        payload = json.loads(json_report.render([]))
        self.assertEqual(payload["schema_version"], "1.0")
        self.assertEqual(payload["analysis_status"], "completed")
        self.assertEqual(payload["workflow_status"], "clean")
        self.assertIsNone(payload["analysis_error"])
        self.assertEqual(payload["summary"], {"total": 0, "errors": 0, "warnings": 0, "info": 0})

    def test_findings_totals_and_context(self):
        items = [diagnostic("NM101", Severity.ERROR, "$.nodes"),
                 diagnostic("NM202", Severity.WARNING), diagnostic("NM501", Severity.INFO)]
        payload = json.loads(json_report.render(items))
        self.assertEqual(payload["workflow_status"], "issues_found")
        self.assertEqual(payload["summary"], {"total": 3, "errors": 1, "warnings": 1, "info": 1})
        self.assertEqual(payload["diagnostics"][0]["json_path"], "$.nodes")
        self.assertEqual(payload["diagnostics"][0]["remediation"], "Inspect the workflow.")

    def test_warning_only_report_is_not_mislabeled_clean(self):
        payload = json.loads(json_report.render([diagnostic("NM202", Severity.WARNING)]))
        self.assertEqual(payload["analysis_status"], "completed")
        self.assertEqual(payload["workflow_status"], "issues_found")
        self.assertEqual(payload["summary"]["errors"], 0)
        self.assertEqual(payload["summary"]["warnings"], 1)

    def test_analysis_failure_is_separate(self):
        error = {"type": "input_error", "message": "Invalid JSON.", "file": "broken.json"}
        payload = json.loads(json_report.render([], analysis_error=error))
        self.assertEqual(payload["analysis_status"], "failed")
        self.assertEqual(payload["workflow_status"], "not_analyzed")
        self.assertEqual(payload["analysis_error"], error)
        self.assertEqual(payload["summary"]["total"], 0)

    def test_terminal_and_json_formats_cover_the_same_findings(self):
        items = [diagnostic("NM101", Severity.ERROR), diagnostic("NM202", Severity.WARNING)]
        terminal_text = terminal.render(items)
        json_payload = json.loads(json_report.render(items))
        for item in items:
            self.assertIn(item.code, terminal_text)
        self.assertEqual([item["code"] for item in json_payload["diagnostics"]], [item.code for item in items])

    def test_large_report_serializes_all_findings(self):
        items = [diagnostic("NM301", Severity.ERROR, f"$.links[{i}]") for i in range(1500)]
        payload = json.loads(json_report.render(items))
        self.assertEqual(len(payload["diagnostics"]), 1500)
        self.assertEqual(payload["summary"]["errors"], 1500)

class TerminalReportTests(unittest.TestCase):
    def test_clean_report(self):
        self.assertEqual(terminal.render([]), "No workflow issues detected.")

    def test_findings_include_context_and_remediation(self):
        result = terminal.render([diagnostic("NM101", Severity.ERROR, "$.nodes")])
        self.assertIn("NM101", result)
        self.assertIn("$.nodes", result)
        self.assertIn("Remediation: Inspect the workflow.", result)

    def test_analysis_failure_is_clear(self):
        result = terminal.render([], analysis_error={"type": "input_error", "message": "Invalid JSON.", "file": "broken.json"})
        self.assertIn("Analysis failed", result)
        self.assertIn("broken.json", result)
        self.assertIn("Invalid JSON.", result)

if __name__ == "__main__":
    unittest.main()
