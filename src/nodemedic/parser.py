"""Read and normalize saved ComfyUI UI workflow JSON."""

import json
from pathlib import Path
from typing import Any

from nodemedic.models import ParsedWorkflow, WorkflowLink, WorkflowNode


class WorkflowInputError(Exception):
    """Raised when a file cannot be read or is not a supported workflow."""


def _is_identifier(value: Any) -> bool:
    return isinstance(value, (str, int)) and not isinstance(value, bool)


def load_workflow(path: str | Path) -> ParsedWorkflow:
    """Load a saved UI workflow without modifying the source file.

    This is the hard acceptance gate of the parser/engine boundary (CLI exit 3).
    It rejects documents that are not even a workflow: root must be a dict,
    'nodes' must be a list, 'links' must be a list or null. A missing or null
    top-level 'links' value defaults to an empty list. Anything it returns has
    passed this gate; per-problem diagnostics are the engine's job
    (analyze_workflow, CLI exit 1).
    """
    file_path = Path(path)
    try:
        text = file_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise WorkflowInputError(f"Could not read '{file_path}': {exc}") from exc

    try:
        document = json.loads(text)
    except json.JSONDecodeError as exc:
        raise WorkflowInputError(
            f"Invalid JSON in '{file_path}' at line {exc.lineno}, "
            f"column {exc.colno}: {exc.msg}"
        ) from exc
    except RecursionError as exc:
        raise WorkflowInputError(
            f"JSON nesting exceeds the parser's safe depth in '{file_path}'."
        ) from exc

    if not isinstance(document, dict):
        raise WorkflowInputError("The JSON root must be an object.")
    if "nodes" not in document or not isinstance(document["nodes"], list):
        raise WorkflowInputError(
            "Not a supported ComfyUI UI workflow: expected a top-level 'nodes' array."
        )

    raw_links = document.get("links", [])
    if raw_links is None:
        raw_links = []
    if not isinstance(raw_links, list):
        raise WorkflowInputError("The top-level 'links' value must be an array.")

    nodes: list[WorkflowNode] = []
    for index, raw_node in enumerate(document["nodes"]):
        if not isinstance(raw_node, dict):
            continue
        node_id = raw_node.get("id")
        if not _is_identifier(node_id):
            node_id = f"<invalid-node-{index}>"
        raw_inputs = raw_node.get("inputs", [])
        raw_outputs = raw_node.get("outputs", [])
        nodes.append(WorkflowNode(
            node_id=node_id,
            node_type=raw_node.get("type") if isinstance(raw_node.get("type"), str) else None,
            inputs=tuple(raw_inputs) if isinstance(raw_inputs, list) else (),
            outputs=tuple(raw_outputs) if isinstance(raw_outputs, list) else (),
            source=raw_node,
        ))

    links: list[WorkflowLink] = []
    for index, raw_link in enumerate(raw_links):
        if not isinstance(raw_link, list) or len(raw_link) != 6:
            continue
        link_id, origin_id, origin_slot, target_id, target_slot, link_type = raw_link
        if not all(_is_identifier(x) for x in (link_id, origin_id, target_id)):
            continue
        if not isinstance(origin_slot, int) or isinstance(origin_slot, bool):
            continue
        if not isinstance(target_slot, int) or isinstance(target_slot, bool):
            continue
        links.append(WorkflowLink(
            link_id, origin_id, origin_slot, target_id, target_slot, link_type, index
        ))

    definitions = document.get("definitions", {})
    if not isinstance(definitions, dict):
        definitions = {}

    workflow_format = _detect_format(document)

    return ParsedWorkflow(
        file_path=file_path,
        source=document,
        nodes=tuple(nodes),
        links=tuple(links),
        definitions=definitions,
        format=workflow_format,
    )


def _detect_format(document: dict[str, Any]) -> str:
    """Detect the ComfyUI workflow format from the parsed JSON document.

    Returns ``saved_ui_workflow`` for documents with a top-level ``nodes``
    array (the editable graph format). Returns ``api_prompt`` for documents
    that look like execution-oriented API prompt JSON (string-keyed nodes
    with ``class_type``). Returns ``unknown`` otherwise.
    """
    if not isinstance(document, dict):
        return "unknown"
    if isinstance(document.get("nodes"), list):
        return "saved_ui_workflow"
    if _looks_like_api_prompt(document):
        return "api_prompt"
    return "unknown"


def _looks_like_api_prompt(document: dict[str, Any]) -> bool:
    """Heuristic: API prompt JSON uses string keys mapping to node objects
    that each contain a ``class_type`` field and an ``inputs`` mapping."""
    if not document:
        return False
    for key, value in document.items():
        if not isinstance(key, str):
            return False
        if not isinstance(value, dict):
            return False
        if "class_type" not in value:
            return False
    return True
