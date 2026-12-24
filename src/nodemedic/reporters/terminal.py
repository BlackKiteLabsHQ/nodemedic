"""Human-readable terminal reporting."""
import unicodedata
from typing import Any
from nodemedic.models import Diagnostic, Severity


def _safe_terminal_text(value: Any) -> str:
    """Escape terminal control and formatting characters in untrusted text."""
    text = str(value)
    safe = []
    for char in text:
        category = unicodedata.category(char)
        if category in {"Cc", "Cf", "Zl", "Zp"}:
            codepoint = ord(char)
            if codepoint <= 0xFF:
                safe.append(f"\\x{codepoint:02x}")
            elif codepoint <= 0xFFFF:
                safe.append(f"\\u{codepoint:04x}")
            else:
                safe.append(f"\\U{codepoint:08x}")
        else:
            safe.append(char)
    return "".join(safe)


def render(diagnostics: list[Diagnostic], *, analysis_error: dict[str, Any] | None = None) -> str:
    """Render findings or a failure that prevented analysis."""
    if analysis_error is not None:
        file_path = analysis_error.get("file")
        location = f" for '{_safe_terminal_text(file_path)}'" if file_path else ""
        lines = [f"Analysis failed{location}: {_safe_terminal_text(analysis_error['message'])}"]
    elif not diagnostics:
        return "No workflow issues detected."
    else:
        lines = []
    for item in diagnostics:
        location = item.json_path or "$"
        lines.append(
            f"{item.severity.value.upper():7} {item.code} "
            f"{_safe_terminal_text(item.file_path)}:{_safe_terminal_text(location)} - "
            f"{_safe_terminal_text(item.title)}: {_safe_terminal_text(item.message)}"
        )
        if item.remediation:
            lines.append(f"        Remediation: {_safe_terminal_text(item.remediation)}")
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
    scan_errors = []
    scan_statuses = []

    for result in results:
        if result.analysis_error is not None and result.analysis_error.get("type") in {
            "scan_limit", "permission", "enumeration", "directory_error", "output_path_error"
        }:
            error_type = result.analysis_error.get("type", "enumeration")
            scan_errors.append(result)
            scan_statuses.append("truncated" if error_type == "scan_limit" else "failed")
            continue
        lines.append(_safe_terminal_text(result.file_path))
        if result.analysis_error is not None:
            error_files += 1
            lines.append(
                f"  Analysis failed: {_safe_terminal_text(result.analysis_error['message'])}"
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
                    f"{_safe_terminal_text(item.file_path)}:{_safe_terminal_text(location)} - "
                    f"{_safe_terminal_text(item.title)}: {_safe_terminal_text(item.message)}"
                )
                if item.remediation:
                    lines.append(f"        Remediation: {_safe_terminal_text(item.remediation)}")
                total_diagnostics += 1
                if item.severity == Severity.ERROR:
                    total_errors += 1
                elif item.severity == Severity.WARNING:
                    total_warnings += 1
                else:
                    total_info += 1

    for result in scan_errors:
        lines.append(
            f"Scan {result.analysis_error.get('type', 'error')}: "
            f"{_safe_terminal_text(result.file_path)}: "
            f"{_safe_terminal_text(result.analysis_error.get('message', 'Directory scan failed.'))}"
        )
    batch_status = (
        "failed" if "failed" in scan_statuses
        else "truncated" if "truncated" in scan_statuses
        else "completed"
    )
    lines.append(f"Batch status: {batch_status}")
    lines.append("")
    lines.append(
        f"Summary: {len(results) - len(scan_errors)} files, "
        f"{clean_files} clean, {error_files} with issues, "
        f"{total_diagnostics} diagnostics "
        f"({total_errors} errors, {total_warnings} warnings, {total_info} info)"
    )
    return "\n".join(lines)
