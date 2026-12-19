"""Machine-readable JSON reporting with a versioned, stable contract."""
import json
from typing import Any
from nodemedic.models import Diagnostic

SCHEMA_VERSION = "1.0"

def render(diagnostics: list[Diagnostic], *, analysis_error: dict[str, Any] | None = None) -> str:
    """Serialize workflow findings separately from analysis failures."""
    errors = sum(item.severity.value == "error" for item in diagnostics)
    warnings = sum(item.severity.value == "warning" for item in diagnostics)
    info = sum(item.severity.value == "info" for item in diagnostics)
    failed = analysis_error is not None
    payload = {
        "schema_version": SCHEMA_VERSION,
        "analysis_status": "failed" if failed else "completed",
        "workflow_status": "not_analyzed" if failed else ("issues_found" if diagnostics else "clean"),
        "analysis_error": analysis_error,
        "diagnostics": [
            {"code": item.code, "severity": item.severity.value, "title": item.title,
             "message": item.message, "file": item.file_path, "json_path": item.json_path,
             "node_id": item.node_id, "link_id": item.link_id,
             "remediation": item.remediation, "details": item.details}
            for item in diagnostics
        ],
        "summary": {"total": len(diagnostics), "errors": errors, "warnings": warnings, "info": info},
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)
