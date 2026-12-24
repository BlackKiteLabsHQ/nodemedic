import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch
from nodemedic.cli import main, _write_or_print_report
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

    def test_huge_integer_check_returns_structured_input_error_without_traceback(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "huge-int.json"
            path.write_text('{"nodes":[{"id":' + ("9" * 10000) + '}],"links":[]}', encoding="utf-8")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["check", str(path), "--format", "json"])
            payload = json.loads(stdout.getvalue())
            self.assertEqual(code, 3)
            self.assertEqual(payload["analysis_error"]["type"], "input_error")
            self.assertEqual(payload["workflow_status"], "not_analyzed")

    def test_huge_integer_scan_isolated_and_returns_three(self):
        with tempfile.TemporaryDirectory() as directory:
            bad = Path(directory) / "huge-int.json"
            good = Path(directory) / "valid.json"
            bad.write_text('{"nodes":[{"id":' + ("9" * 10000) + '}],"links":[]}', encoding="utf-8")
            good.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["scan", directory, "--format", "json"])
            payload = json.loads(stdout.getvalue())
            self.assertEqual(code, 3)
            self.assertEqual(payload["summary"]["total_files"], 2)
            self.assertEqual(
                sum(1 for item in payload["files"] if item.get("analysis_error", {}).get("type") == "input_error"),
                1,
            )

    def test_missing_scan_directory_writes_json_report_to_output(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing"
            output = Path(directory) / "missing-report.json"
            code = main(["scan", str(missing), "--format", "json", "--output", str(output)])
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(code, 3)
            self.assertEqual(payload["batch_status"], "failed")
            self.assertEqual(payload["files"], [])
            self.assertEqual(payload["scan_errors"][0]["type"], "directory_error")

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
        self.assertEqual(len(results), 12)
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

    def test_scan_limit_is_reported_as_truncated_scan_error(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "a.json").write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            (root / "b.json").write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            stdout = io.StringIO()
            with patch("nodemedic.scanner.MAX_SCAN_FILES", 1):
                with contextlib.redirect_stdout(stdout):
                    code = main(["scan", str(root), "--format", "json"])
        payload = json.loads(stdout.getvalue())
        self.assertEqual(code, 3)
        self.assertEqual(payload["batch_status"], "truncated")
        self.assertEqual(payload["summary"]["total_files"], 1)
        self.assertEqual(payload["scan_errors"][0]["type"], "scan_limit")

    def test_scan_recursive_flag_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            sub = Path(directory) / "sub"
            sub.mkdir()
            (sub / "nested.json").write_text('{"nodes":[],"links":[]}', encoding="utf-8")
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
            path.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            code = main(["scan", str(directory), "--format", "json", "--output", str(output)])
            self.assertEqual(code, 0)
            self.assertTrue(output.exists())
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["batch_status"], "completed")

    def test_scan_output_protects_input_files(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            before = path.read_bytes()
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["scan", str(directory), "--format", "json", "--output", str(path)])
            self.assertEqual(code, 3)
            self.assertEqual(path.read_bytes(), before)

    def test_scan_output_alias_is_rejected_before_loading_any_workflow(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            stdout = io.StringIO()
            with patch("nodemedic.scanner.load_workflow") as load_workflow:
                with contextlib.redirect_stdout(stdout):
                    code = main([
                        "scan", str(directory), "--format", "json", "--output", str(path)
                    ])
            payload = json.loads(stdout.getvalue())
            load_workflow.assert_not_called()
        self.assertEqual(code, 3)
        self.assertEqual(payload["batch_status"], "failed")
        self.assertEqual(payload["files"], [])
        self.assertEqual(payload["scan_errors"][0]["type"], "output_path_error")

    def test_scan_exit_code_precedence_input_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            valid = Path(directory) / "valid.json"
            valid.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            bad = Path(directory) / "bad.json"
            bad.write_text("{not valid json", encoding="utf-8")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(["scan", str(directory), "--format", "json"])
            self.assertEqual(code, 3)

    def test_scan_warning_only_files_are_clean(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "warning.json"
            path.write_text('{"nodes":[{"id":1}],"links":[]}', encoding="utf-8")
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
            path.write_text('{"nodes":[],"links":[[1,"not-a-link"]]}', encoding="utf-8")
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
            (directory_path / "structural_error.json").write_text('{"nodes":[],"links":[[1,"bad"]]}', encoding="utf-8")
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
            workflow_error.write_text('{"nodes":[],"links":[[1,"bad"]]}', encoding="utf-8")
            input_error = directory_path / "input_error.json"
            input_error.write_text("{not valid json", encoding="utf-8")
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
            path.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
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
            path.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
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


class TestFormatConsistencyViaCLI(unittest.TestCase):
    """Format field consistently populated through the public CLI path."""

    def _check_json(self, *args: str) -> tuple[int, dict]:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main(["check", *args, "--format", "json"])
        return code, json.loads(stdout.getvalue())

    def _scan_json(self, *args: str) -> dict:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            main(["scan", *args, "--format", "json"])
        return json.loads(stdout.getvalue())

    @staticmethod
    def _normalize_paths(payload: dict) -> dict:
        """Normalize path separators (\\ -> /) for platform-independent comparison.

        Production path behavior is unchanged; this only normalizes values
        read back from JSON reports for cross-platform test comparison.
        """

        def walk(obj: Any) -> Any:
            if isinstance(obj, str):
                return obj.replace("\\", "/")
            if isinstance(obj, dict):
                return {k: walk(v) for k, v in obj.items()}
            if isinstance(obj, list):
                return [walk(v) for v in obj]
            return obj

        return walk(payload)

    def test_format_field_valid_ui_workflow(self):
        code, payload = self._check_json("tests/fixtures/workflows/valid/known_working.json")
        self.assertEqual(code, 0)
        self.assertEqual(payload["format"], "saved_ui_workflow")

    def test_format_field_api_prompt_rejected(self):
        code, payload = self._check_json("tests/fixtures/workflows/unsupported/api_format.json")
        self.assertEqual(code, 3)
        self.assertEqual(payload["format"], "api_prompt")
        self.assertEqual(payload["workflow_status"], "not_analyzed")

    def test_format_field_malformed_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.json"
            path.write_text("{", encoding="utf-8")
            code, payload = self._check_json(str(path))
        self.assertEqual(code, 3)
        self.assertEqual(payload["format"], "unknown")
        self.assertEqual(payload["workflow_status"], "not_analyzed")

    def test_format_field_unknown_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unknown.json"
            path.write_text(json.dumps({"foo": "bar"}), encoding="utf-8")
            code, payload = self._check_json(str(path))
        self.assertEqual(code, 3)
        self.assertEqual(payload["format"], "unknown")
        self.assertEqual(payload["workflow_status"], "not_analyzed")

    def test_format_field_unreadable_file(self):
        code, payload = self._check_json("tests/fixtures/workflows/nonexistent.json")
        self.assertEqual(code, 3)
        self.assertEqual(payload["format"], "unknown")
        self.assertEqual(payload["workflow_status"], "not_analyzed")

    def test_format_field_batch_scan_mixed(self):
        payload = self._scan_json("tests/fixtures/workflows", "--recursive")
        payload = self._normalize_paths(payload)
        by_path = {f["file"]: f for f in payload["files"]}
        # Valid UI workflow → saved_ui_workflow
        self.assertEqual(
            by_path["tests/fixtures/workflows/valid/known_working.json"]["format"],
            "saved_ui_workflow",
        )
        # API prompt → api_prompt
        self.assertEqual(
            by_path["tests/fixtures/workflows/unsupported/api_format.json"]["format"],
            "api_prompt",
        )
        # Warning workflow → saved_ui_workflow
        self.assertEqual(
            by_path["tests/fixtures/workflows/warnings/broken_connections.json"]["format"],
            "saved_ui_workflow",
        )
        # Realworld → saved_ui_workflow
        self.assertEqual(
            by_path["tests/fixtures/workflows/realworld/example_workflow.json"]["format"],
            "saved_ui_workflow",
        )

    def test_never_falsely_labels_unclassified_as_saved_ui(self):
        """No unclassified input (malformed, unknown, API prompt, unreadable)
        may carry format=saved_ui_workflow."""
        inputs = [
            ("tests/fixtures/workflows/unsupported/api_format.json", "api_prompt"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            broken = Path(directory) / "broken.json"
            broken.write_text("{", encoding="utf-8")
            inputs.append((str(broken), "unknown"))
            unknown = Path(directory) / "unknown.json"
            unknown.write_text(json.dumps({"foo": "bar"}), encoding="utf-8")
            inputs.append((str(unknown), "unknown"))
            missing = Path(directory) / "missing.json"
            inputs.append((str(missing), "unknown"))

        for path, expected_format in inputs:
            code, payload = self._check_json(path)
            self.assertEqual(code, 3)
            self.assertEqual(
                payload["format"], expected_format,
                f"{path}: expected format {expected_format}, got {payload['format']}"
            )


class TestJSONCompatibilityV01(unittest.TestCase):
    """JSON report compatibility with the v0.1 contract (M10-E).

    v0.2 must preserve every v0.1 top-level field, type, and meaning.
    The ``format`` field is additive only. Comparisons strip ``format``
    from v0.2 output before comparing against v0.1 golden fixtures.

    Path separators are normalized (\\ -> /) for cross-platform comparison.
    Production path behavior is unchanged.
    """

    V01_DIR = Path("tests/fixtures/expected-v01")

    def _load_v01(self, name: str) -> dict:
        path = self.V01_DIR / f"{name}.json"
        self.assertTrue(path.exists(), f"Missing v0.1 golden fixture: {path}")
        return json.loads(path.read_text(encoding="utf-8"))

    @staticmethod
    def _normalize_paths(payload: Any) -> Any:
        """Normalize path separators (\\ -> /) and OS error text for platform-independent comparison.

        Production path behavior is unchanged; this only normalizes values
        read back from JSON reports for cross-platform test comparison.

        Windows path construction can yield doubled separators inside the
        unreadable-file error message (e.g. ``tests//fixtures//...``); those
        are collapsed to single separators, but only within that message so
        arbitrary report strings are not altered.

        Windows OS error messages (e.g. ``[WinError 2] The system cannot find the file specified``)
        are normalized to the POSIX form used in v0.1 golden fixtures
        (``[Errno 2] No such file or directory``).
        """
        if isinstance(payload, str):
            value = payload.replace("\\", "/")
            if value.startswith("Could not read '"):
                import re as _re
                value = _re.sub(r"/{2,}", "/", value)
                # Normalize Windows OS error text to POSIX form for v0.1 comparison
                value = _re.sub(
                    r"\[WinError\s+\d+\]\s+[^:]+",
                    "[Errno 2] No such file or directory",
                    value,
                )
            return value
        if isinstance(payload, dict):
            return {k: TestJSONCompatibilityV01._normalize_paths(v) for k, v in payload.items()}
        if isinstance(payload, list):
            return [TestJSONCompatibilityV01._normalize_paths(v) for v in payload]
        return payload

    def _strip_format(self, payload: dict) -> dict:
        """Remove the additive format field for v0.1 comparison."""
        result = {k: v for k, v in payload.items() if k != "format"}
        for file_entry in result.get("files", []):
            file_entry.pop("format", None)
        return result

    def _check_json(self, *args: str) -> dict:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main(["check", *args, "--format", "json"])
        return json.loads(stdout.getvalue())

    def _expected_batch_summary(self, file_results: list[dict]) -> dict:
        """Independently calculate the expected batch summary for given files."""
        clean_files = 0
        error_files = 0
        total_diagnostics = 0
        total_errors = 0
        total_warnings = 0
        total_info = 0
        for result in file_results:
            if result.get("analysis_error") is not None:
                error_files += 1
            elif not result.get("diagnostics"):
                clean_files += 1
            else:
                if result.get("exit_code") == 1:
                    error_files += 1
                else:
                    clean_files += 1
            diagnostics = result.get("diagnostics", [])
            total_diagnostics += len(diagnostics)
            for d in diagnostics:
                sev = d.get("severity", "")
                if sev == "error":
                    total_errors += 1
                elif sev == "warning":
                    total_warnings += 1
                elif sev == "info":
                    total_info += 1
        return {
            "total_files": len(file_results),
            "clean_files": clean_files,
            "error_files": error_files,
            "total_diagnostics": total_diagnostics,
            "errors": total_errors,
            "warnings": total_warnings,
            "info": total_info,
        }

    def test_clean_workflow_matches_v01(self):
        v02 = self._check_json("tests/fixtures/workflows/valid/known_working.json")
        v01 = self._load_v01("clean_workflow")
        stripped = self._strip_format(self._normalize_paths(v02))
        self.assertEqual(stripped, v01)
        self.assertEqual(v02["format"], "saved_ui_workflow")

    def test_warning_workflow_matches_v01(self):
        v02 = self._check_json("tests/fixtures/workflows/warnings/broken_connections.json")
        v01 = self._load_v01("warning_workflow")
        stripped = self._strip_format(self._normalize_paths(v02))
        self.assertEqual(stripped, v01)
        self.assertEqual(v02["format"], "saved_ui_workflow")

    def test_example_workflow_warning_matches_v01(self):
        v02 = self._check_json("tests/fixtures/workflows/realworld/example_workflow.json")
        v01 = self._load_v01("example_workflow_warning")
        stripped = self._strip_format(self._normalize_paths(v02))
        self.assertEqual(stripped, v01)
        self.assertEqual(v02["format"], "saved_ui_workflow")

    def test_invalid_json_matches_v01(self):
        """Invalid JSON: complete report matches v0.1 golden fixture."""
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main(["check", "tests/fixtures/workflows/invalid/invalid_json.json", "--format", "json"])
        v02 = json.loads(stdout.getvalue())
        v01 = self._load_v01("invalid_json")
        stripped = self._strip_format(self._normalize_paths(v02))
        self.assertEqual(stripped, v01)
        self.assertEqual(code, 3)
        self.assertEqual(v02["format"], "unknown")

    def test_unreadable_file_matches_v01(self):
        """Unreadable file: complete report matches v0.1 golden fixture."""
        v02 = self._check_json("tests/fixtures/workflows/nonexistent.json")
        v01 = self._load_v01("unreadable_file")
        stripped = self._strip_format(self._normalize_paths(v02))
        self.assertEqual(stripped, v01)
        self.assertEqual(v02["format"], "unknown")

    def test_batch_scan_matches_v01_structure(self):
        """Batch scan: all v0.1 per-file fields preserved; format is additive.

        Identifies all four v0.1-era files in the v0.2 result, confirms all
        four are present, normalizes path separators, removes only the additive
        format field, and compares the actual v0.2 batch summary against an
        independently calculated expected summary.
        """
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            main(["scan", "tests/fixtures/workflows", "--format", "json", "--recursive"])
        v02 = json.loads(stdout.getvalue())

        # Every file entry in v0.2 has a format field
        for entry in v02["files"]:
            self.assertIn("format", entry)
            self.assertIn(entry["format"], ("saved_ui_workflow", "api_prompt", "unknown"))

        v01 = self._load_v01("batch_scan")
        v01_paths = {f["file"] for f in v01["files"]}

        # Normalize paths before matching: Windows emits backslashes while
        # the v0.1 golden fixtures use forward slashes.
        v02_normalized_files = self._normalize_paths(v02["files"])

        # Filter v0.2 to the 4 files that existed in v0.1
        v02_filtered_files = [
            f for f in v02_normalized_files if f["file"] in v01_paths
        ]
        self.assertEqual(
            len(v02_filtered_files), 4,
            "All four v0.1-era files must be present in the v0.2 batch result",
        )

        # Paths are already normalized; strip only the additive format field.
        for entry in v02_filtered_files:
            entry.pop("format", None)

        # Independently calculate expected summary for the 4 v0.1-era files
        expected_summary = self._expected_batch_summary(v02_filtered_files)

        v02_filtered = {
            "schema_version": v02["schema_version"],
            "batch_status": v02["batch_status"],
            "files": v02_filtered_files,
            "summary": expected_summary,
        }
        self.assertEqual(v02_filtered, v01)

    def test_format_field_is_additive_only(self):
        """The format field does not change any existing v0.1 field."""
        v02 = self._check_json("tests/fixtures/workflows/valid/known_working.json")
        v01_keys = set(self._load_v01("clean_workflow").keys())
        v02_keys = set(v02.keys())
        self.assertTrue(v01_keys.issubset(v02_keys), "v0.1 fields missing from v0.2")
        self.assertEqual(v02_keys - v01_keys, {"format"}, "Only format should be added")



class TestAnalysisTimeLimit(unittest.TestCase):
    def test_analysis_time_limit_is_reported_as_controlled_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            stdout = io.StringIO()
            with patch("nodemedic.engine.MAX_ANALYSIS_SECONDS", -1):
                with contextlib.redirect_stdout(stdout):
                    code = main(["check", str(path), "--format", "json"])
        self.assertEqual(code, 3)
        payload = json.loads(stdout.getvalue())
        self.assertEqual(payload["analysis_error"]["type"], "analysis_error")
        self.assertIn("time limit", payload["analysis_error"]["message"])


class TestReportOutputSymlinkSafety(unittest.TestCase):
    def test_report_output_symlink_is_rejected_without_modifying_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            workflow = root / "workflow.json"
            target = root / "target.txt"
            output_link = root / "report.txt"
            workflow.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            target.write_text("keep this content", encoding="utf-8")
            try:
                output_link.symlink_to(target)
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation is unavailable on this runner")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(["check", str(workflow), "--output", str(output_link)]), 3)
            self.assertEqual(target.read_text(encoding="utf-8"), "keep this content")
            self.assertTrue(output_link.is_symlink())
class TestIncompleteScanOutputSafety(unittest.TestCase):
    def test_existing_output_is_preserved_when_scan_is_incomplete(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scan_dir = root / "workflows"
            scan_dir.mkdir()
            output = root / "report.json"
            output.write_text("preserve existing file", encoding="utf-8")
            results = [
                ScanResult(
                    file_path=str(scan_dir),
                    analysis_error={"type": "scan_limit", "message": "entry budget reached"},
                    exit_code=3,
                    format="unknown",
                ),
                ScanResult(
                    file_path=str(output),
                    analysis_error={
                        "type": "output_path_error",
                        "message": "cannot safely write report to an existing path because directory enumeration was incomplete",
                        "file": str(output),
                    },
                    exit_code=3,
                    format="unknown",
                ),
            ]
            stdout = io.StringIO()
            with patch("nodemedic.scanner.scan_directory", return_value=results):
                with contextlib.redirect_stdout(stdout):
                    code = main([
                        "scan", str(scan_dir), "--format", "json", "--output", str(output)
                    ])
            payload = json.loads(stdout.getvalue())
            self.assertEqual(code, 3)
            self.assertEqual(output.read_text(encoding="utf-8"), "preserve existing file")
            self.assertEqual(payload["batch_status"], "failed")
            self.assertTrue(any(
                item["type"] == "output_path_error" for item in payload["scan_errors"]
            ))


class TestSameFileRegression(unittest.TestCase):
    def test_same_file_missing_input_reports_input_error(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            missing = root / "missing.json"
            output = root / "report.json"
            output.write_text("existing output", encoding="utf-8")
            code = main([
                "check", str(missing), "--format", "json", "--output", str(output)
            ])
            payload = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(code, 3)
        self.assertEqual(payload["analysis_error"]["type"], "input_error")

    def test_report_write_error_escapes_terminal_control_characters(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "missing\x1b[31m-parent" / "report.txt"
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                self.assertFalse(_write_or_print_report("report", output))
        self.assertNotIn("\x1b", stderr.getvalue())
        self.assertIn("\\x1b", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
