"""Diagnostic construction helpers."""

from nodemedic.models import Diagnostic, Severity


def error(code, title, message, file_path, *, json_path=None, node_id=None,
          link_id=None, remediation=None):
    return Diagnostic(code, Severity.ERROR, title, message, file_path,
                      json_path, node_id, link_id, remediation)


def warning(code, title, message, file_path, *, json_path=None, node_id=None,
            link_id=None, remediation=None):
    return Diagnostic(code, Severity.WARNING, title, message, file_path,
                      json_path, node_id, link_id, remediation)
