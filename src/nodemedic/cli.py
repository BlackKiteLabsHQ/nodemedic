"""Command-line interface for NodeMedic."""
import argparse
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

from nodemedic import __version__
from nodemedic.engine import AnalysisLimitError, analyze_workflow
from nodemedic.parser import WorkflowInputError, load_workflow
from nodemedic.reporters import json_report, terminal
from nodemedic.models import ScanResult

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="nodemedic", description="Static diagnostics for saved ComfyUI UI workflow files.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="Analyse one workflow file.")
    check.add_argument("workflow", type=Path, help="Path to a saved workflow JSON file.")
    check.add_argument("--format", choices=("terminal", "json"), default="terminal")
    check.add_argument("--output", type=Path, help="Write the report to this file.")
    scan = commands.add_parser("scan", help="Analyze all workflow files in a directory.")
    scan.add_argument("directory", type=Path, help="Directory containing workflow JSON files.")
    scan.add_argument("--format", choices=("terminal", "json"), default="terminal")
    scan.add_argument("--output", type=Path, help="Write the report to this file.")
    scan.add_argument(
        "--recursive", action="store_true", help="Scan subdirectories recursively."
    )
    return parser

def _same_file(input_path: Path, output_path: Path) -> bool:
    try:
        input_resolved = input_path.resolve()
        output_resolved = output_path.resolve()
        if input_resolved == output_resolved:
            return True
        # Only check samefile if input file exists — avoid misclassifying
        # a missing input and an existing output as the same file.
        # Also handle the case where output doesn't exist yet (e.g. during
        # scan + write), which should not be treated as the same file.
        if not input_path.exists():
            return False
        if not output_path.exists():
            return False
        return os.path.samefile(input_path, output_path)
    except OSError:
        return True

def _render_report(output_format: str, diagnostics: list, analysis_error: dict[str, Any] | None = None, workflow_format: str = "unknown") -> str:
    if output_format == "json":
        return json_report.render(diagnostics, analysis_error=analysis_error, workflow_format=workflow_format)
    return terminal.render(diagnostics, analysis_error=analysis_error)

def _safe_cli_text(value: Any) -> str:
    """Escape terminal control and formatting characters in CLI error text."""
    return terminal._safe_terminal_text(value)


def _write_or_print_report(report: str, output_path: Path | None) -> bool:
    if output_path is None:
        print(report)
        return True
    temporary_path = None
    try:
        # Never follow a caller-supplied output symlink. Write beside the
        # destination and atomically replace it so a path swap cannot redirect
        # report bytes into an existing target file.
        if output_path.is_symlink():
            raise OSError("report output path must not be a symbolic link")
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n",
            dir=output_path.parent, prefix=f".{output_path.name}.",
            suffix=".tmp", delete=False,
        ) as stream:
            temporary_path = Path(stream.name)
            stream.write(report + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_path, output_path)
    except OSError as exc:
        if temporary_path is not None:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                pass
        print(f"nodemedic: could not write report '{_safe_cli_text(output_path)}': {_safe_cli_text(exc)}", file=sys.stderr)
        return False
    return True


def _render_batch_report(output_format: str, results: list) -> str:
    if output_format == "json":
        return json_report.render_batch(results)
    return terminal.render_batch(results)

def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "check":
        if args.output and _same_file(args.workflow, args.output):
            message = "report output must not refer to the input workflow file"
            if args.format == "json":
                error = {"type": "output_path_error", "message": message, "file": str(args.workflow)}
                print(_render_report("json", [], error, workflow_format="unknown"))
            else:
                print(f"nodemedic: {_safe_cli_text(message)}", file=sys.stderr)
            return 3
        try:
            workflow = load_workflow(args.workflow)
        except WorkflowInputError as exc:
            error = {"type": "input_error", "message": str(exc), "file": str(args.workflow)}
            report = _render_report(args.format, [], error, workflow_format=getattr(exc, "format", "unknown"))
            if not _write_or_print_report(report, args.output):
                return 3
            return 3
        try:
            diagnostics = analyze_workflow(workflow)
        except (RecursionError, AnalysisLimitError) as exc:
            error = {
                "type": "analysis_error",
                "message": str(exc) if isinstance(exc, AnalysisLimitError) else "Workflow nesting exceeds the analyzer's safe depth.",
                "file": str(args.workflow),
            }
            report = _render_report(args.format, [], error, workflow_format=workflow.format)
            if not _write_or_print_report(report, args.output):
                return 3
            return 3
        report = _render_report(args.format, diagnostics, workflow_format=workflow.format)
        if not _write_or_print_report(report, args.output):
            return 3
        return 1 if any(item.severity.value == "error" for item in diagnostics) else 0
    if args.command == "scan":
        if not args.directory.is_dir():
            message = f"directory not found: {args.directory}"
            error = {
                "type": "directory_error",
                "message": message,
                "file": str(args.directory),
            }
            report = _render_batch_report(
                args.format,
                [ScanResult(
                    file_path=str(args.directory),
                    analysis_error=error,
                    exit_code=3,
                    format="unknown",
                )],
            )
            if not _write_or_print_report(report, args.output):
                return 3
            return 3
        from nodemedic.scanner import scan_directory

        results = scan_directory(
            str(args.directory),
            recursive=args.recursive,
            output_path=args.output,
        )
        report = _render_batch_report(args.format, results)
        output_error = next(
            (
                result for result in results
                if result.analysis_error is not None
                and result.analysis_error.get("type") == "output_path_error"
            ),
            None,
        )
        if output_error is not None:
            message = output_error.analysis_error.get("message", "Invalid report output path.")
            if args.format == "json":
                print(report)
            else:
                print(f"nodemedic: {_safe_cli_text(message)}", file=sys.stderr)
            return 3
        if not _write_or_print_report(report, args.output):
            return 3
        has_input_errors = any(r.exit_code == 3 for r in results)
        if has_input_errors:
            return 3
        has_workflow_errors = any(r.exit_code == 1 for r in results)
        return 1 if has_workflow_errors else 0
    parser.error("Unsupported command.")
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
