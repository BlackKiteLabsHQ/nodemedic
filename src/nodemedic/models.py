"""Core immutable data models used by NodeMedic."""

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(frozen=True)
class Diagnostic:
    code: str
    severity: Severity
    title: str
    message: str
    file_path: str
    json_path: str | None = None
    node_id: str | int | None = None
    link_id: str | int | None = None
    remediation: str | None = None
    details: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class WorkflowNode:
    node_id: str | int
    node_type: str | None
    inputs: tuple[Any, ...] = ()
    outputs: tuple[Any, ...] = ()
    source: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class WorkflowLink:
    link_id: str | int
    origin_id: str | int
    origin_slot: int
    target_id: str | int
    target_slot: int
    link_type: Any
    source_index: int


@dataclass(frozen=True)
class ParsedWorkflow:
    file_path: Path
    source: dict[str, Any]
    nodes: tuple[WorkflowNode, ...]
    links: tuple[WorkflowLink, ...]
    definitions: dict[str, Any] = field(default_factory=dict)
    format: str = "saved_ui_workflow"


@dataclass(frozen=True)
class ScanResult:
    """Result of analyzing a single workflow file during a directory scan."""

    file_path: str
    diagnostics: tuple[Diagnostic, ...] = ()
    analysis_error: dict[str, Any] | None = None
    exit_code: int = 0  # 0 clean, 1 workflow errors, 3 input/analysis/scan error
    format: str = "unknown"
