import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from nodemedic.cli import main
from nodemedic.models import ScanResult

class CliTests(unittest.TestCase):
    def test_valid_workflow_returns_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["check", str(path)]), 0)

    def test_workflow_errors_return_one(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text('{"nodes":[{"id":1,"type":"A"}],"links":[[1,1,0,2,0,"IMAGE"]]}', encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["check", str(path)]), 1)

    def test_invalid_json_returns_three_with_structured_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.json"
            path.write_text("{not-json", encoding="utf-8")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["check", str(path), "--format", "json"])
            payload = json.loads(stdout.getvalue())
            self.assertEqual(code, 3)
            self.assertEqual(payload["analysis_status"], "failed")
            self.assertEqual(payload["workflow_status"], "not_analyzed")
            self.assertEqual(payload["analysis_error"]["type"], "input_error")
            self.assertEqual(payload["analysis_error"]["file"], str(path))

    def test_missing_file_writes_structured_json_report(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.json"
            output = Path(directory) / "report.json"
            code = main(["check", str(path), "--format", "json", "--output", str(output)])
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(code, 3)
            self.assertEqual(payload["analysis_status"], "failed")
            self.assertEqual(payload["analysis_error"]["type"], "input_error")

    def test_successful_workflow_writes_report_to_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            output = Path(directory) / "report.json"
            workflow = {"nodes": [{"id": 1, "type": "TestNode"}], "links": []}
            original = json.dumps(workflow)
            path.write_text(original, encoding="utf-8")
            code = main(["check", str(path), "--format", "json", "--output", str(output)])
            self.assertEqual(code, 0)
            self.assertTrue(output.exists(), "report.json was not created")
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["analysis_status"], "completed")
            self.assertEqual(payload["workflow_status"], "clean")
            self.assertEqual(payload["summary"]["total"], 0)
            self.assertEqual(path.read_text(encoding="utf-8"), original, "workflow file was modified")

    def test_large_workflow_produces_valid_report(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "large-workflow.json"
            workflow = {"nodes": [{"id": index, "type": "TestNode"} for index in range(2000)], "links": []}
            path.write_text(json.dumps(workflow), encoding="utf-8")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["check", str(path), "--format", "json"])
            payload = json.loads(stdout.getvalue())
            self.assertEqual(code, 0)
            self.assertEqual(payload["analysis_status"], "completed")
            self.assertEqual(payload["workflow_status"], "clean")
            self.assertEqual(payload["summary"]["total"], 0)

    def test_output_cannot_overwrite_input(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            original = '{"nodes":[],"links":[]}'
            path.write_text(original, encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                code = main(["check", str(path), "--output", str(path)])
            self.assertEqual(code, 3)
            self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_output_cannot_alias_input_through_symlink(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "workflow.json"
            alias = Path(directory) / "alias.json"
            original = '{"nodes":[],"links":[]}'
            source.write_text(original, encoding="utf-8")
            alias.symlink_to(source)
            with contextlib.redirect_stderr(io.StringIO()):
                code = main(["check", str(source), "--output", str(alias)])
            self.assertEqual(code, 3)
            self.assertEqual(source.read_text(encoding="utf-8"), original)

    def test_version_flag_exits_zero(self):
        with self.assertRaises(SystemExit) as raised:
            main(["--version"])
        self.assertEqual(raised.exception.code, 0)

    def test_check_analysis_recursion_error_is_structured(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "deep.json"
            path.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            stdout = io.StringIO()
            with patch("nodemedic.cli.analyze_workflow", side_effect=RecursionError):
                with contextlib.redirect_stdout(stdout):
                    code = main(["check", str(path), "--format", "json"])
            payload = json.loads(stdout.getvalue())
            self.assertEqual(code, 3)
            self.assertEqual(payload["analysis_status"], "failed")
            self.assertEqual(payload["analysis_error"]["type"], "analysis_error")

    def test_scan_unreadable_file_does_not_stop_other_files(self):
        from nodemedic.scanner import scan_directory
        from nodemedic.parser import WorkflowInputError

        with tempfile.TemporaryDirectory() as directory:
            unreadable = Path(directory) / "01_unreadable.json"
            readable = Path(directory) / "02_valid.json"
            unreadable.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            readable.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            real_loader = __import__("nodemedic.scanner", fromlist=["load_workflow"]).load_workflow

            def load_with_permission_failure(path):
                if Path(path).name == unreadable.name:
                    raise WorkflowInputError(f"Could not read '{path}': permission denied")
                return real_loader(path)

            with patch("nodemedic.scanner.load_workflow", side_effect=load_with_permission_failure):
                results = scan_directory(directory)

        self.assertEqual([Path(item.file_path).name for item in results],
                         ["01_unreadable.json", "02_valid.json"])
        self.assertEqual(results[0].exit_code, 3)
        self.assertEqual(results[0].analysis_error["type"], "input_error")
        self.assertEqual(results[1].exit_code, 0)
        self.assertIsNone(results[1].analysis_error)

    def test_scan_analysis_recursion_error_does_not_stop_other_files(self):
        from nodemedic.scanner import scan_directory
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "01_deep.json"
            second = Path(directory) / "02_valid.json"
            first.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            second.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            with patch("nodemedic.scanner.analyze_workflow", side_effect=[RecursionError, []]):
                results = scan_directory(directory)
        self.assertEqual([Path(item.file_path).name for item in results], ["01_deep.json", "02_valid.json"])
        self.assertEqual(results[0].exit_code, 3)
        self.assertEqual(results[0].analysis_error["type"], "analysis_error")
        self.assertEqual(results[1].exit_code, 0)
        self.assertIsNone(results[1].analysis_error)

    def test_scan_result_defaults(self):
        result = ScanResult(file_path="workflow.json")
        self.assertEqual(result.file_path, "workflow.json")
        self.assertEqual(result.diagnostics, ())
        self.assertIsNone(result.analysis_error)
        self.assertEqual(result.exit_code, 0)

    def test_scan_result_with_error(self):
        from nodemedic.models import Diagnostic, Severity
        diag = Diagnostic("NM301", Severity.ERROR, "Malformed link", "bad link", "wf.json")
        result = ScanResult(
            file_path="workflow.json",
            diagnostics=(diag,),
            exit_code=1,
        )
        self.assertEqual(result.exit_code, 1)
        self.assertEqual(len(result.diagnostics), 1)
        self.assertEqual(result.diagnostics[0].code, "NM301")

    def test_scan_directory_all_fixtures(self):
        from nodemedic.scanner import scan_directory
        results = scan_directory("tests/fixtures/workflows", recursive=True)
        self.assertEqual(len(results), 11)
        by_path = {Path(r.file_path).as_posix(): r for r in results}
        self.assertEqual(by_path["tests/fixtures/workflows/valid/known_working.json"].exit_code, 0)
        self.assertEqual(by_path["tests/fixtures/workflows/warnings/broken_connections.json"].exit_code, 0)
        self.assertEqual(by_path["tests/fixtures/workflows/realworld/example_workflow.json"].exit_code, 0)
        self.assertEqual(by_path["tests/fixtures/workflows/unsupported/api_format.json"].exit_code, 3)
        # New M10-B UI compatibility fixtures all pass (clean, exit 0)
        for ui_name in ("minimal.json", "with_unknown_fields.json", "with_groups.json",
                        "unknown_node_types.json", "with_widget_variants.json",
                        "missing_optional_fields.json"):
            key = f"tests/fixtures/workflows/ui/{ui_name}"
            self.assertIn(key, by_path)
            self.assertEqual(by_path[key].exit_code, 0, f"{ui_name} should be clean")
        # invalid_field_types.json has NM103 + NM301 errors -> exit 1
        self.assertEqual(
            by_path["tests/fixtures/workflows/ui/invalid_field_types.json"].exit_code, 1
        )

    def test_scan_directory_with_all_fixture_types(self):
        with tempfile.TemporaryDirectory() as directory:
            from pathlib import Path
            import shutil
            fixtures = Path("tests/fixtures/workflows")
            for sub in ("valid", "warnings", "unsupported"):
                for f in (fixtures / sub).glob("*.json"):
                    shutil.copy(f, Path(directory) / f.name)
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["scan", str(directory), "--format", "json"])
            self.assertEqual(code, 3)
            payload = json.loads(stdout.getvalue())
            self.assertEqual(payload["batch_status"], "completed")
            self.assertEqual(payload["summary"]["total_files"], 3)
            self.assertEqual(len(payload["files"]), 3)
            files_by_path = {f["file"]: f for f in payload["files"]}
            self.assertIn("known_working.json", str(files_by_path))
            self.assertIn("broken_connections.json", str(files_by_path))
            self.assertIn("api_format.json", str(files_by_path))

    def test_scan_missing_directory_returns_three(self):
        with contextlib.redirect_stdout(io.StringIO()):
            code = main(["scan", "/nonexistent/directory"])
        self.assertEqual(code, 3)

    def test_scan_recursive_flag_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            sub = Path(directory) / "sub"
            sub.mkdir()
            (sub / "nested.json").write_text('{"nodes":[],"links":[]}')
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["scan", str(directory), "--recursive", "--format", "json"])
            self.assertEqual(code, 0)
            payload = json.loads(stdout.getvalue())
            self.assertEqual(payload["summary"]["total_files"], 1)

    def test_scan_output_file_written(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            output = Path(directory) / "report.json"
            path.write_text('{"nodes":[],"links":[]}')
            code = main(["scan", str(directory), "--format", "json", "--output", str(output)])
            self.assertEqual(code, 0)
            self.assertTrue(output.exists())
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["batch_status"], "completed")

    def test_scan_output_protects_input_files(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text('{"nodes":[],"links":[]}')
            before = path.read_bytes()
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["scan", str(directory), "--format", "json", "--output", str(path)])
            self.assertEqual(code, 3)
            self.assertEqual(path.read_bytes(), before)

    def test_scan_exit_code_precedence_input_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            valid = Path(directory) / "valid.json"
            valid.write_text('{"nodes":[],"links":[]}')
            bad = Path(directory) / "bad.json"
            bad.write_text("{not valid json")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["scan", str(directory), "--format", "json"])
            self.assertEqual(code, 3)

    def test_scan_warning_only_files_are_clean(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "warning.json"
            path.write_text('{"nodes":[{"id":1}],"links":[]}')
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["scan", str(directory), "--format", "json"])
            self.assertEqual(code, 0)
            payload = json.loads(stdout.getvalue())
            self.assertEqual(payload["summary"]["clean_files"], 1)
            self.assertEqual(payload["summary"]["error_files"], 0)

    def test_scan_terminal_output_contains_diagnostics(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "error.json"
            path.write_text('{"nodes":[],"links":[[1,"not-a-link"]]}')
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["scan", str(directory), "--format", "terminal"])
            self.assertEqual(code, 1)
            output = stdout.getvalue()
            self.assertIn("error.json", output)
            self.assertIn("NM301", output)
            self.assertIn("ERROR", output)

    def test_scan_mixed_fixture_each_result_asserted(self):
        with tempfile.TemporaryDirectory() as directory:
            import shutil
            directory_path = Path(directory)
            fixtures = Path("tests/fixtures/workflows")
            shutil.copy(fixtures / "valid" / "known_working.json", directory_path / "known_working.json")
            shutil.copy(fixtures / "warnings" / "broken_connections.json", directory_path / "broken_connections.json")
            shutil.copy(fixtures / "unsupported" / "api_format.json", directory_path / "api_format.json")
            (directory_path / "structural_error.json").write_text('{"nodes":[],"links":[[1,"bad"]]}')
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["scan", str(directory_path), "--format", "json"])
            self.assertEqual(code, 3)
            payload = json.loads(stdout.getvalue())
            files = {Path(f["file"]).name: f for f in payload["files"]}
            self.assertEqual(files["known_working.json"]["exit_code"], 0)
            self.assertEqual(files["broken_connections.json"]["exit_code"], 0)
            warning_diagnostics = files["broken_connections.json"]["diagnostics"]
            self.assertEqual([item["code"] for item in warning_diagnostics], ["NM305"])
            self.assertEqual({item["severity"] for item in warning_diagnostics}, {"warning"})
            self.assertEqual(files["structural_error.json"]["exit_code"], 1)
            self.assertGreaterEqual(len(files["structural_error.json"]["diagnostics"]), 1)
            self.assertEqual(files["api_format.json"]["exit_code"], 3)
            self.assertEqual(files["api_format.json"]["diagnostics"], [])
            self.assertIn("analysis_error", files["api_format.json"])

    def test_scan_exit_code_precedence_workflow_and_input_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            directory_path = Path(directory)
            workflow_error = directory_path / "workflow_error.json"
            workflow_error.write_text('{"nodes":[],"links":[[1,"bad"]]}')
            input_error = directory_path / "input_error.json"
            input_error.write_text("{not valid json")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["scan", str(directory_path), "--format", "json"])
            self.assertEqual(code, 3)
            payload = json.loads(stdout.getvalue())
            files = {Path(f["file"]).name: f for f in payload["files"]}
            self.assertEqual(files["workflow_error.json"]["exit_code"], 1)
            self.assertGreaterEqual(len(files["workflow_error.json"]["diagnostics"]), 1)
            self.assertEqual(files["input_error.json"]["exit_code"], 3)
            self.assertIn("analysis_error", files["input_error.json"])

    def test_scan_output_protects_symlink_alias(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text('{"nodes":[],"links":[]}')
            output = Path(directory) / "report.json"
            try:
                output.symlink_to(path)
            except OSError:
                self.skipTest("symlinks not supported on this platform")
            before = path.read_bytes()
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["scan", str(directory), "--format", "json", "--output", str(output)])
            self.assertEqual(code, 3)
            self.assertEqual(path.read_bytes(), before)

    def test_scan_output_protects_hardlink_alias(self):
        with tempfile.TemporaryDirectory() as directory:
            directory_path = Path(directory)
            path = directory_path / "workflow.json"
            path.write_text('{"nodes":[],"links":[]}')
            output = directory_path / "report.json"
            if not hasattr(os, "link"):
                self.skipTest("hard links not supported on this platform")
            try:
                os.link(path, output)
            except OSError:
                self.skipTest("hard links not supported on this platform")
            before = path.read_bytes()
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["scan", str(directory_path), "--format", "json", "--output", str(output)])
            self.assertEqual(code, 3)
            self.assertEqual(path.read_bytes(), before)

    def test_realworld_workflow_passes_check(self):
        path = Path("tests/fixtures/workflows/realworld/example_workflow.json")
        with contextlib.redirect_stdout(io.StringIO()):
            code = main(["check", str(path)])
        self.assertEqual(code, 0)


class TestM10BUiCompatibility(unittest.TestCase):
    """ComfyUI saved UI workflow compatibility tests (M10-B)."""

    UI_DIR = Path("tests/fixtures/workflows/ui")

    def _check(self, name: str):
        path = self.UI_DIR / name
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main(["check", str(path), "--format", "json"])
        return code, json.loads(stdout.getvalue())

    def test_minimal_ui_workflow_is_clean(self):
        code, payload = self._check("minimal.json")
        self.assertEqual(code, 0)
        self.assertEqual(payload["analysis_status"], "completed")
        self.assertEqual(payload["workflow_status"], "clean")
        self.assertEqual(payload["format"], "saved_ui_workflow")
        self.assertEqual(payload["diagnostics"], [])

    def test_ui_workflow_with_unknown_fields_tolerated(self):
        code, payload = self._check("with_unknown_fields.json")
        self.assertEqual(code, 0)
        self.assertEqual(payload["workflow_status"], "clean")
        self.assertEqual(payload["format"], "saved_ui_workflow")
        self.assertEqual(payload["diagnostics"], [])

    def test_ui_workflow_with_groups_tolerated(self):
        code, payload = self._check("with_groups.json")
        self.assertEqual(code, 0)
        self.assertEqual(payload["workflow_status"], "clean")
        self.assertEqual(payload["format"], "saved_ui_workflow")
        self.assertEqual(payload["diagnostics"], [])

    def test_ui_workflow_with_unknown_node_types_tolerated(self):
        code, payload = self._check("unknown_node_types.json")
        self.assertEqual(code, 0)
        self.assertEqual(payload["workflow_status"], "clean")
        self.assertEqual(payload["format"], "saved_ui_workflow")
        self.assertEqual(payload["diagnostics"], [])

    def test_ui_workflow_with_widget_variants_clean(self):
        code, payload = self._check("with_widget_variants.json")
        self.assertEqual(code, 0)
        self.assertEqual(payload["workflow_status"], "clean")
        self.assertEqual(payload["format"], "saved_ui_workflow")
        self.assertEqual(payload["diagnostics"], [])

    def test_ui_workflow_with_missing_optional_fields_clean(self):
        code, payload = self._check("missing_optional_fields.json")
        self.assertEqual(code, 0)
        self.assertEqual(payload["workflow_status"], "clean")
        self.assertEqual(payload["format"], "saved_ui_workflow")
        self.assertEqual(payload["diagnostics"], [])

    def test_ui_workflow_with_invalid_field_types_reports_errors(self):
        code, payload = self._check("invalid_field_types.json")
        self.assertEqual(code, 1)
        self.assertEqual(payload["workflow_status"], "issues_found")
        self.assertEqual(payload["format"], "saved_ui_workflow")
        codes = [d["code"] for d in payload["diagnostics"]]
        self.assertIn("NM103", codes)
        self.assertIn("NM301", codes)

    def test_format_field_present_in_json_report(self):
        """Format field is additive and present in all JSON reports."""
        path = Path("tests/fixtures/workflows/valid/known_working.json")
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main(["check", str(path), "--format", "json"])
        payload = json.loads(stdout.getvalue())
        self.assertIn("format", payload)
        self.assertEqual(payload["format"], "saved_ui_workflow")

    def test_m9_fixtures_still_pass_after_format_change(self):
        """Regression guard: all six M9 fixtures remain valid after format detection added."""
        from nodemedic.cli import main as check_main
        m9_dir = Path("tests/fixtures/m9")
        expected = {
            "m9-01-clean-workflow.json": 0,
            "m9-02-warning-link.json": 0,
            "m9-03-missing-node.json": 1,
            "m9-05-nested-subgraph.json": 0,
            "m9-06-large-workflow.json": 0,
            "m9-07-clean-multi-link.json": 0,
        }
        for name, expected_code in expected.items():
            path = m9_dir / name
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = check_main(["check", str(path), "--format", "json"])
            self.assertEqual(code, expected_code, f"{name} exit code changed after format detection")


if __name__ == "__main__":
    unittest.main()
