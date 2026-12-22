"""Directory scanning for batch workflow analysis."""

import os
from pathlib import Path

from nodemedic.engine import AnalysisLimitError, analyze_workflow
from nodemedic.models import ScanResult, Severity
from nodemedic.parser import WorkflowInputError, load_workflow


def scan_directory(directory_path: str, recursive: bool = False) -> list[ScanResult]:
    """Analyze every .json workflow file in a directory.

    Each file is analyzed independently. A file that fails to load or parse
    is recorded as a failed result (exit_code 3) and does not prevent other
    files from being analyzed. Results are sorted by file path for stable
    output.

    Returns a list of ScanResult, one per discovered .json file.
    """
    directory = Path(directory_path)
    if not directory.is_dir():
        return []

    if recursive:
        paths = []
        for current, directory_names, file_names in os.walk(directory, followlinks=False):
            current_path = Path(current)
            # Prune symlinked directories explicitly; do not rely on platform-
            # specific recursive glob behavior.
            directory_names[:] = [
                name for name in directory_names
                if not (current_path / name).is_symlink()
            ]
            paths.extend(
                current_path / name
                for name in file_names
                if name.lower().endswith(".json")
                and not (current_path / name).is_symlink()
            )
        paths.sort()
    else:
        paths = sorted(
            path for path in directory.glob("*.json")
            if not path.is_symlink() and path.is_file()
        )

    results: list[ScanResult] = []
    for path in paths:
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

    return results
