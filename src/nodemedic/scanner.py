"""Directory scanning for batch workflow analysis."""

import os
import time
from pathlib import Path

from nodemedic.engine import AnalysisLimitError, analyze_workflow
from nodemedic.models import ScanResult, Severity
from nodemedic.parser import WorkflowInputError, load_workflow

MAX_SCAN_FILES = 10_000
MAX_SCAN_DIRECTORIES = 10_000
MAX_SCAN_DEPTH = 32
MAX_SCAN_SECONDS = 120.0


def _scan_limit_result(directory: Path, message: str) -> ScanResult:
    return ScanResult(
        file_path=str(directory),
        analysis_error={
            "type": "scan_limit_error",
            "message": message,
            "file": str(directory),
        },
        exit_code=3,
        format="unknown",
    )


def scan_directory(directory_path: str, recursive: bool = False) -> list[ScanResult]:
    """Analyze a bounded number of JSON files in an explicitly selected directory."""
    directory = Path(directory_path)
    if not directory.is_dir():
        return []

    started = time.monotonic()
    walk_error = None
    paths = []

    if recursive:
        directories_visited = 0
        walk_errors = []
        for current, directory_names, file_names in os.walk(directory, followlinks=False, onerror=walk_errors.append):
            if time.monotonic() - started > MAX_SCAN_SECONDS:
                walk_error = f"Directory scan exceeded the {MAX_SCAN_SECONDS:.0f}-second time limit."
                break
            directories_visited += 1
            if directories_visited > MAX_SCAN_DIRECTORIES:
                walk_error = f"Directory scan exceeds the maximum of {MAX_SCAN_DIRECTORIES} directories."
                break
            current_path = Path(current)
            depth = len(current_path.relative_to(directory).parts)
            directory_names[:] = [
                name for name in directory_names
                if not (current_path / name).is_symlink()
            ]
            if depth >= MAX_SCAN_DEPTH and directory_names:
                walk_error = f"Directory scan exceeds the maximum depth of {MAX_SCAN_DEPTH}."
                break
            for name in file_names:
                candidate = current_path / name
                if name.lower().endswith(".json") and not candidate.is_symlink():
                    paths.append(candidate)
                    if len(paths) > MAX_SCAN_FILES:
                        walk_error = f"Directory scan exceeds the maximum of {MAX_SCAN_FILES} JSON files."
                        break
            if walk_error:
                break
        if walk_errors and not walk_error:
            walk_error = f"Could not enumerate a directory: {walk_errors[0]}"
    else:
        try:
            candidates = directory.glob("*.json")
            for candidate in candidates:
                if time.monotonic() - started > MAX_SCAN_SECONDS:
                    walk_error = f"Directory scan exceeded the {MAX_SCAN_SECONDS:.0f}-second time limit."
                    break
                if not candidate.is_symlink() and candidate.is_file():
                    paths.append(candidate)
                    if len(paths) > MAX_SCAN_FILES:
                        walk_error = f"Directory scan exceeds the maximum of {MAX_SCAN_FILES} JSON files."
                        break
        except OSError as exc:
            walk_error = f"Could not enumerate directory: {exc}"

    paths = sorted(paths[:MAX_SCAN_FILES])
    results: list[ScanResult] = []
    if walk_error:
        results.append(_scan_limit_result(directory, walk_error))

    deadline = started + MAX_SCAN_SECONDS
    for path in paths:
        if time.monotonic() > deadline:
            results.append(
                _scan_limit_result(
                    directory,
                    f"Directory analysis exceeded the {MAX_SCAN_SECONDS:.0f}-second time limit.",
                )
            )
            break
        try:
            workflow = load_workflow(path)
        except WorkflowInputError as exc:
            results.append(
                ScanResult(
                    file_path=str(path),
                    analysis_error={
                        "type": "input_error",
                        "message": str(exc),
                        "file": str(path),
                    },
                    exit_code=3,
                    format=getattr(exc, "format", "unknown"),
                )
            )
            continue

        try:
            diagnostics = analyze_workflow(workflow)
        except (RecursionError, AnalysisLimitError) as exc:
            results.append(
                ScanResult(
                    file_path=str(path),
                    analysis_error={
                        "type": "analysis_error",
                        "message": str(exc) if isinstance(exc, AnalysisLimitError) else "Workflow nesting exceeds the analyzer's safe depth.",
                        "file": str(path),
                    },
                    exit_code=3,
                    format=workflow.format,
                )
            )
            continue

        exit_code = 1 if any(d.severity == Severity.ERROR for d in diagnostics) else 0
        results.append(
            ScanResult(
                file_path=str(path),
                diagnostics=tuple(diagnostics),
                exit_code=exit_code,
                format=workflow.format,
            )
        )

    return sorted(results, key=lambda result: result.file_path)
