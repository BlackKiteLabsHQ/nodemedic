"""Machine-readable JSON reporting with a versioned, stable contract."""
import json
from typing import Any
from nodemedic.models import Diagnostic, Severity, ScanResult

SCHEMA_VERSION = "1.0"

def render(diagnostics: list[Diagnostic], *, analysis_error: dict[str, Any] | None = None, workflow_format: str = "unknown") -> str:
    """Serialize workflow findings separately from analysis failures."""
    errors = sum(item.severity.value == "error" for item in diagnostics)
    warnings = sum(item.severity.value == "warning" for item in diagnostics)
    info = sum(item.severity.value == "info" for item in diagnostics)
    failed = analysis_error is not None
    payload = {
        "schema_version": SCHEMA_VERSION,
        "format": workflow_format,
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


def render_batch(results: list[ScanResult]) -> str:
    """Serialize per-file results plus an aggregate summary for batch scans."""
    files: list[dict[str, Any]] = []
    clean_files = 0
    error_files = 0
    total_diagnostics = 0
    total_errors = 0
    total_warnings = 0
    total_info = 0
    scan_errors: list[dict[str, Any]] = []
    scan_statuses: list[str] = []

    for result in results:
        if result.analysis_error is not None and result.analysis_error.get("type") in {
            "scan_limit", "permission", "enumeration", "directory_error", "output_path_error"
        }:
            error_type = result.analysis_error.get("type", "enumeration")
            scan_errors.append({
                "type": error_type,
                "directory": result.file_path,
                "message": result.analysis_error.get("message", "Directory scan failed."),
            })
            scan_statuses.append(
                "truncated" if error_type == "scan_limit" else "failed"
            )
            continue

        file_payload: dict[str, Any] = {"file": result.file_path, "exit_code": result.exit_code, "format": result.format}
        if result.analysis_error is not None:
            error_files += 1
            file_payload["analysis_error"] = result.analysis_error
            file_payload["diagnostics"] = []
        elif not result.diagnostics:
            clean_files += 1
            file_payload["diagnostics"] = []
        else:
            if result.exit_code == 1:
                error_files += 1
            else:
                clean_files += 1
            file_payload["diagnostics"] = [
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
                for item in result.diagnostics
            ]
            total_diagnostics += len(result.diagnostics)
            for item in result.diagnostics:
                if item.severity == Severity.ERROR:
                    total_errors += 1
                elif item.severity == Severity.WARNING:
                    total_warnings += 1
                else:
                    total_info += 1
        files.append(file_payload)

    batch_status = (
        "failed" if "failed" in scan_statuses
        else "truncated" if "truncated" in scan_statuses
        else "completed"
    )
    payload = {
        "schema_version": SCHEMA_VERSION,
        "batch_status": batch_status,
        "scan_errors": scan_errors,
        "files": files,
        "summary": {
            "total_files": len(files),
            "clean_files": clean_files,
            "error_files": error_files,
            "total_diagnostics": total_diagnostics,
            "errors": total_errors,
            "warnings": total_warnings,
            "info": total_info,
        },
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)
