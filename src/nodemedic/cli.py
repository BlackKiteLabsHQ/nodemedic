"""Command-line interface for NodeMedic."""

import argparse
import os
from pathlib import Path

from nodemedic import __version__
from nodemedic.engine import analyze_workflow
from nodemedic.parser import WorkflowInputError, load_workflow
from nodemedic.reporters import json_report, terminal


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="nodemedic",
        description="Static diagnostics for saved ComfyUI UI workflow files.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="Analyse one workflow file.")
    check.add_argument("workflow", type=Path, help="Path to a saved workflow JSON file.")
    check.add_argument("--format", choices=("terminal", "json"), default="terminal")
    check.add_argument("--output", type=Path, help="Write the report to this file.")
    return parser


def _same_file(input_path: Path, output_path: Path) -> bool:
    try:
        if input_path.resolve() == output_path.resolve():
            return True
        return output_path.exists() and os.path.samefile(input_path, output_path)
    except OSError:
        return True


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "check":
        try:
            workflow = load_workflow(args.workflow)
        except WorkflowInputError as exc:
            parser.exit(3, f"nodemedic: input error: {exc}\n")
        if args.output and _same_file(args.workflow, args.output):
            parser.exit(3, "nodemedic: report output must not refer to the input workflow file\n")
        diagnostics = analyze_workflow(workflow)
        report = json_report.render(diagnostics) if args.format == "json" else terminal.render(diagnostics)
        if args.output:
            try:
                args.output.write_text(report + "\n", encoding="utf-8")
            except OSError as exc:
                parser.exit(3, f"nodemedic: could not write report: {exc}\n")
        else:
            print(report)
        return 1 if any(x.severity.value == "error" for x in diagnostics) else 0
    parser.error("Unsupported command.")
    return 2
