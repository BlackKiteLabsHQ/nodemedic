"""Human-readable terminal reporting."""
from typing import Any
from nodemedic.models import Diagnostic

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
