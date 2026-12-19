"""Human-readable terminal reporting."""
from typing import Any
from nodemedic.models import Diagnostic, Severity

def render(diagnostics: list[Diagnostic], *, analysis_error: dict[str, Any] | None = None) -> str:
    """Render findings or a failure that prevented analysis."""
    if analysis_error is not None:
        file_path = analysis_error.get("file")
        location = f" for '{file_path}'" if file_path else ""
        lines = [f"Analysis failed{location}: {analysis_error['message']}"]
    elif not diagnostics:
        return "No workflow issues detected."
    else:
        lines = []
    for item in diagnostics:
        location = item.json_path or "$"
        lines.append(
            f"{item.severity.value.upper():7} {item.code} "
            f"{item.file_path}:{location} - {item.title}: {item.message}"
        )
        if item.remediation:
            lines.append(f"        Remediation: {item.remediation}")
    return "\n".join(lines)


def render_batch(results: list) -> str:
    """Render per-file results plus an aggregate summary for terminal output."""
    lines: list[str] = []
    clean_files = 0
    error_files = 0
    total_diagnostics = 0
    total_errors = 0
    total_warnings = 0
    total_info = 0

    for result in results:
        lines.append(result.file_path)
        if result.analysis_error is not None:
            error_files += 1
            lines.append(
                f"  Analysis failed: {result.analysis_error['message']}"
            )
        elif not result.diagnostics:
            clean_files += 1
            lines.append("  No workflow issues detected.")
        else:
            if result.exit_code == 1:
                error_files += 1
            else:
                clean_files += 1
            for item in result.diagnostics:
                location = item.json_path or "$"
                lines.append(
                    f"  {item.severity.value.upper():7} {item.code} "
                    f"{item.file_path}:{location} - {item.title}: {item.message}"
                )
                if item.remediation:
                    lines.append(f"        Remediation: {item.remediation}")
                total_diagnostics += 1
                if item.severity == Severity.ERROR:
                    total_errors += 1
                elif item.severity == Severity.WARNING:
                    total_warnings += 1
                else:
                    total_info += 1

    lines.append("")
    lines.append(
        f"Summary: {len(results)} files, "
        f"{clean_files} clean, {error_files} with issues, "
        f"{total_diagnostics} diagnostics "
        f"({total_errors} errors, {total_warnings} warnings, {total_info} info)"
    )
    return "\n".join(lines)
