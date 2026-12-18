"""Human-readable terminal reporting."""

from nodemedic.models import Diagnostic


def render(diagnostics: list[Diagnostic]) -> str:
    if not diagnostics:
        return "No workflow issues detected."
    lines: list[str] = []
    for item in diagnostics:
        location = item.json_path or "$"
        lines.append(
            f"{item.severity.value.upper():7} {item.code} "
            f"{item.file_path}:{location} - {item.title}: {item.message}"
        )
        if item.remediation:
            lines.append(f"        Remediation: {item.remediation}")
    return "\n".join(lines)
