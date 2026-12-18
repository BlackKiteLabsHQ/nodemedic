"""Machine-readable JSON reporting."""

import json

from nodemedic.models import Diagnostic


def render(diagnostics: list[Diagnostic]) -> str:
    payload = {
        "diagnostics": [
            {
                "code": item.code,
                "severity": item.severity.value,
                "title": item.title,
                "message": item.message,
                "file": item.file_path,
                "json_path": item.json_path,
                "node_id": item.node_id,
                "link_id": item.link_id,
                "remediation": item.remediation,
                "details": item.details,
            }
            for item in diagnostics
        ],
        "summary": {
            "total": len(diagnostics),
            "errors": sum(x.severity.value == "error" for x in diagnostics),
            "warnings": sum(x.severity.value == "warning" for x in diagnostics),
            "info": sum(x.severity.value == "info" for x in diagnostics),
        },
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)
