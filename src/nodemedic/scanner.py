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
MAX_SCAN_ENTRIES = 100_000  # Total directory entries (files + subdirs)


def _scan_limit_result(directory: Path, message: str, error_type: str = "scan_limit") -> ScanResult:
    """Create a scan limit result.

    error_type should be one of: "scan_limit", "permission", "enumeration".
    The file_path is set to the directory only when the error prevents
    file enumeration entirely; partial results use actual file paths.
    """
    return ScanResult(
        file_path=str(directory),
        analysis_error={
            "type": error_type,
            "message": message,
        },
        exit_code=3,
        format="unknown",
    )


def _enumerate_json_paths(directory: Path, recursive: bool, started: float) -> tuple[list[Path], str | None]:
    """Enumerate candidate files incrementally, enforcing limits before buffering.

    os.scandir() yields one entry at a time. The traversal retains at most one
    iterator per active directory and buffers no more than MAX_SCAN_FILES paths.
    No directory listing or unbounded candidate-path collection is created.
    """
    paths: list[Path] = []
    total_entries = 0
    directories_visited = 1
    deadline = started + MAX_SCAN_SECONDS
    iterators: list[tuple[Path, object, int]] = []

    def check_time() -> str | None:
        if time.monotonic() > deadline:
            return f"Directory scan exceeded the {MAX_SCAN_SECONDS:.0f}-second time limit."
        return None

    def open_directory(path: Path, depth: int) -> str | None:
        nonlocal directories_visited
        error = check_time()
        if error:
            return error
        try:
            iterator = os.scandir(path)
        except OSError as exc:
            return f"Could not enumerate directory '{path}': {exc}"
        iterators.append((path, iterator, depth))
        return None

    error = open_directory(directory, 0)
    if error:
        return paths, error

    try:
        while iterators:
            error = check_time()
            if error:
                break
            current_path, iterator, depth = iterators[-1]
            try:
                entry = next(iterator)
            except StopIteration:
                iterator.close()
                iterators.pop()
                continue
            except OSError as exc:
                error = f"Could not enumerate directory '{current_path}': {exc}"
                break

            total_entries += 1
            if total_entries > MAX_SCAN_ENTRIES:
                error = f"Directory scan exceeds the maximum of {MAX_SCAN_ENTRIES} directory entries."
                break

            error = check_time()
            if error:
                break
            try:
                # Never follow or include symlinks, including dangling links.
                if entry.is_symlink():
                    continue
                if entry.is_dir(follow_symlinks=False):
                    if not recursive:
                        continue
                    if depth >= MAX_SCAN_DEPTH:
                        error = f"Directory scan exceeds the maximum depth of {MAX_SCAN_DEPTH}."
                        break
                    directories_visited += 1
                    if directories_visited > MAX_SCAN_DIRECTORIES:
                        error = f"Directory scan exceeds the maximum of {MAX_SCAN_DIRECTORIES} directories."
                        break
                    error = open_directory(Path(entry.path), depth + 1)
                    if error:
                        break
                    continue
                if entry.is_file(follow_symlinks=False) and entry.name.lower().endswith(".json"):
                    if len(paths) >= MAX_SCAN_FILES:
                        error = f"Directory scan exceeds the maximum of {MAX_SCAN_FILES} JSON files."
                        break
                    paths.append(Path(entry.path))
            except OSError as exc:
                error = f"Could not inspect directory entry in '{current_path}': {exc}"
                break
    finally:
        for _, iterator, _ in reversed(iterators):
            try:
                iterator.close()
            except OSError:
                pass

    return sorted(paths[:MAX_SCAN_FILES]), error


def scan_directory(directory_path: str, recursive: bool = False) -> list[ScanResult]:
    """Analyze a bounded number of JSON files in an explicitly selected directory."""
    directory = Path(directory_path)
    if not directory.is_dir():
        return []

    started = time.monotonic()
    paths, walk_error = _enumerate_json_paths(directory, recursive, started)
    results: list[ScanResult] = []
    if walk_error:
        # Distinguish enumeration failures from resource-limit truncation.
        if "Could not enumerate" in walk_error:
            results.append(_scan_limit_result(directory, walk_error, error_type="enumeration"))
        else:
            results.append(_scan_limit_result(directory, walk_error))

    deadline = started + MAX_SCAN_SECONDS
    for path in paths:
        if time.monotonic() > deadline:
            results.append(
                _scan_limit_result(
                    directory,
                    f"Directory analysis exceeded the {MAX_SCAN_SECONDS:.0f}-second time limit.",
                    error_type="scan_limit",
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
