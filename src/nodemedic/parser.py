"""Read and normalize saved ComfyUI UI workflow JSON."""

import json
from pathlib import Path
from typing import Any

from nodemedic.models import ParsedWorkflow, WorkflowLink, WorkflowNode

# Maximum accepted input size. Larger files are rejected before parsing to
# avoid unbounded memory use and denial-of-service via crafted inputs.
MAX_INPUT_BYTES = 10 * 1024 * 1024  # 10 MiB
MAX_JSON_DEPTH = 128
MAX_SUBGRAPH_DEPTH = 32
MAX_TOTAL_NODES = 100_000
MAX_TOTAL_LINKS = 200_000
MAX_TOTAL_SUBGRAPHS = 10_000
MAX_TOTAL_ENTRIES = 700_000  # Aggregate entry budget for traversal bounding
MAX_JSON_INTEGER_DIGITS = 4300  # Consistent integer-token limit across supported Python versions


class WorkflowInputError(Exception):
    """Raised when a file cannot be read or is not a supported workflow.

    Carries the detected format so callers can report it even when the
    document is rejected.
    """

    def __init__(self, message: str, format: str = "unknown"):
        super().__init__(message)
        self.format = format


def _is_identifier(value: Any) -> bool:
    return isinstance(value, (str, int)) and not isinstance(value, bool)


def _reject_nonstandard_json_constant(value: str):
    """Reject NaN and Infinity extensions that are not valid RFC 8259 JSON."""
    raise ValueError(f"Non-standard JSON numeric constant: {value}")


def _parse_json_integer(value: str) -> int:
    """Apply a consistent integer-token limit on Python 3.10+."""
    digits = value[1:] if value.startswith("-") else value
    if len(digits) > MAX_JSON_INTEGER_DIGITS:
        raise ValueError(
            f"JSON integer literal exceeds the maximum of {MAX_JSON_INTEGER_DIGITS} digits"
        )
    return int(value)


def load_workflow(path: str | Path) -> ParsedWorkflow:
    """Load a saved UI workflow without modifying the source file.

    This is the hard acceptance gate of the parser/engine boundary (CLI exit 3).
    Classification happens *before* format-specific acceptance checks so that
    API-prompt-shaped and otherwise unclassified documents are identified with
    their correct format value even though they are rejected. A missing or null
    top-level 'links' value defaults to an empty list. Anything it returns has
    passed this gate; per-problem diagnostics are the engine's job
    (analyze_workflow, CLI exit 1).
    """
    file_path = Path(path)
    # Read at most limit + 1 bytes. A stat()-then-read_text() check is
    # vulnerable to a file-growth race and does not bound the actual read.
    try:
        with file_path.open("rb") as source_file:
            raw = source_file.read(MAX_INPUT_BYTES + 1)
    except OSError as exc:
        raise WorkflowInputError(
            f"Could not read '{file_path}': {exc}", format="unknown"
        ) from exc
    if len(raw) > MAX_INPUT_BYTES:
        raise WorkflowInputError(
            f"Input file exceeds maximum size of {MAX_INPUT_BYTES} bytes: '{file_path}'.",
            format="unknown",
        )
    try:
        text = raw.decode("utf-8")
    except UnicodeError as exc:
        raise WorkflowInputError(
            f"Could not read '{file_path}': {exc}", format="unknown"
        ) from exc

    try:
        document = json.loads(text, parse_int=_parse_json_integer, parse_constant=_reject_nonstandard_json_constant)
    except json.JSONDecodeError as exc:
        raise WorkflowInputError(
            f"Invalid JSON in '{file_path}' at line {exc.lineno}, "
            f"column {exc.colno}: {exc.msg}",
            format="unknown",
        ) from exc
    except ValueError as exc:
        raise WorkflowInputError(
            f"Invalid JSON value in '{file_path}': {exc}",
            format="unknown",
        ) from exc
    except RecursionError as exc:
        raise WorkflowInputError(
            f"JSON nesting exceeds the parser's safe depth in '{file_path}'.",
            format="unknown",
        ) from exc

    # Classification BEFORE acceptance checks: identify the format first,
    # then decide whether to accept or reject.
    workflow_format = _detect_format(document)
    _enforce_document_limits(document, file_path, workflow_format)

    if workflow_format == "api_prompt":
        raise WorkflowInputError(
            "Not a supported ComfyUI UI workflow: expected a top-level 'nodes' array.",
            format=workflow_format,
        )
    if workflow_format == "unknown":
        if not isinstance(document, dict):
            raise WorkflowInputError(
                "The JSON root must be an object.", format=workflow_format
            )
        raise WorkflowInputError(
            "Not a supported ComfyUI UI workflow: expected a top-level 'nodes' array.",
            format=workflow_format,
        )

    # Acceptance checks for saved_ui_workflow documents.
    if not isinstance(document, dict):
        raise WorkflowInputError("The JSON root must be an object.", format="unknown")
    if "nodes" not in document or not isinstance(document["nodes"], list):
        raise WorkflowInputError(
            "Not a supported ComfyUI UI workflow: expected a top-level 'nodes' array.",
            format="saved_ui_workflow",
        )

    raw_links = document.get("links", [])
    if raw_links is None:
        raw_links = []
    if not isinstance(raw_links, list):
        raise WorkflowInputError(
            "The top-level 'links' value must be an array.",
            format="saved_ui_workflow",
        )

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

    return ParsedWorkflow(
        file_path=file_path,
        source=document,
        nodes=tuple(nodes),
        links=tuple(links),
        definitions=definitions,
        format=workflow_format,
    )


def _make_child_iter(children, parent_depth, subgraph_depth):
    """Create an iterator over children with proper depth binding.

    Using a function (not a generator expression) ensures that depth and
    subgraph_depth are bound by value, not by reference.
    """
    return iter((child, parent_depth + 1, subgraph_depth) for child in children)


def _make_other_iter(value, parent_depth, subgraph_depth):
    """Create an iterator over non-subgraph values of a dict.

    Using a function ensures that parent_depth and subgraph_depth are
    bound by value, not by reference.
    """
    return iter(
        (v, parent_depth + 1, subgraph_depth)
        for k, v in value.items()
        # A valid subgraphs array is traversed by the dedicated bounded path
        # below. Malformed non-array values must still be traversed normally;
        # otherwise nested data under a malformed key bypasses depth/entry caps.
        if k != "subgraphs" or not isinstance(v, list)
    )


def _enforce_document_limits(
    document: Any,
    file_path: Path,
    workflow_format: str,
    _stack_observer=None,
) -> None:
    """Reject parsed documents whose structure exceeds documented resource caps.

    Uses an iterator-frame depth-first traversal: the stack holds iterators
    and minimal traversal state, NOT all children of a wide collection.  This
    bounds stack memory to O(nesting depth) regardless of collection width.

    Keeps depth, node, link, subgraph and aggregate-entry limits.  Every JSON
    collection entry is counted exactly once.
    """
    total_nodes = total_links = total_subgraphs = 0
    total_entries = 0

    # Stack of iterators.  Each iterator yields (value, depth, subgraph_depth).
    # Stack depth is bounded by JSON nesting depth, not collection width.
    stack = [iter([(document, 0, 0)])]

    while stack:
        current_iter = stack[-1]
        try:
            value, depth, subgraph_depth = next(current_iter)
        except StopIteration:
            stack.pop()
            if _stack_observer is not None:
                _stack_observer(len(stack))
            continue

        if _stack_observer is not None:
            _stack_observer(len(stack))

        if depth > MAX_JSON_DEPTH:
            raise WorkflowInputError(
                f"JSON nesting exceeds the maximum depth of {MAX_JSON_DEPTH} in '{file_path}'.",
                format=workflow_format,
            )

        if isinstance(value, dict):
            # Count this dict's entries (key-value pairs) exactly once.
            total_entries += len(value)
            if total_entries > MAX_TOTAL_ENTRIES:
                raise WorkflowInputError(
                    f"Workflow exceeds the aggregate entry budget of {MAX_TOTAL_ENTRIES} entries: '{file_path}'.",
                    format=workflow_format,
                )

            # Node/link/subgraph limits.
            nodes = value.get("nodes")
            if isinstance(nodes, list):
                total_nodes += len(nodes)
                if total_nodes > MAX_TOTAL_NODES:
                    raise WorkflowInputError(
                        f"Workflow exceeds the maximum of {MAX_TOTAL_NODES} nodes: '{file_path}'.",
                        format=workflow_format,
                    )
            links = value.get("links")
            if isinstance(links, list):
                total_links += len(links)
                if total_links > MAX_TOTAL_LINKS:
                    raise WorkflowInputError(
                        f"Workflow exceeds the maximum of {MAX_TOTAL_LINKS} links: '{file_path}'.",
                        format=workflow_format,
                    )
            definitions = value.get("subgraphs")
            if isinstance(definitions, list):
                total_subgraphs += len(definitions)
                next_subgraph_depth = subgraph_depth + 1
                if total_subgraphs > MAX_TOTAL_SUBGRAPHS:
                    raise WorkflowInputError(
                        f"Workflow exceeds the maximum of {MAX_TOTAL_SUBGRAPHS} subgraph definitions: '{file_path}'.",
                        format=workflow_format,
                    )
                if next_subgraph_depth > MAX_SUBGRAPH_DEPTH:
                    raise WorkflowInputError(
                        f"Workflow exceeds the maximum subgraph depth of {MAX_SUBGRAPH_DEPTH}: '{file_path}'.",
                        format=workflow_format,
                    )
                # The subgraphs list is a JSON collection even though it is
                # traversed through a specialized iterator. Count its entries
                # and account for both the list and each child in JSON depth.
                definitions_depth = depth + 1
                if definitions_depth > MAX_JSON_DEPTH:
                    raise WorkflowInputError(
                        f"JSON nesting exceeds the maximum depth of {MAX_JSON_DEPTH} in '{file_path}'.",
                        format=workflow_format,
                    )
                total_entries += len(definitions)
                if total_entries > MAX_TOTAL_ENTRIES:
                    raise WorkflowInputError(
                        f"Workflow exceeds the aggregate entry budget of {MAX_TOTAL_ENTRIES} entries: '{file_path}'.",
                        format=workflow_format,
                    )
                # Push definitions iterator (bounded stack growth). The list
                # itself occupies depth+1; its items occupy depth+2.
                if definitions:
                    stack.append(_make_child_iter(definitions, depth + 1, next_subgraph_depth))
            # Push other values iterator (bounded stack growth) — always, for every dict.
            stack.append(_make_other_iter(value, depth, subgraph_depth))

        elif isinstance(value, list):
            # Count this list's entries exactly once.
            total_entries += len(value)
            if total_entries > MAX_TOTAL_ENTRIES:
                raise WorkflowInputError(
                    f"Workflow exceeds the aggregate entry budget of {MAX_TOTAL_ENTRIES} entries: '{file_path}'.",
                    format=workflow_format,
                )
            if value:
                stack.append(_make_child_iter(value, depth, subgraph_depth))
        # Primitives: nothing to do.



def _detect_format(document: dict[str, Any]) -> str:
    """Detect the ComfyUI workflow format from the parsed JSON document.

    Classification happens before acceptance checks so that API-prompt-shaped
    and otherwise unclassified documents are identified with their correct
    format value even though they are rejected.

    Returns ``api_prompt`` for documents that look like execution-oriented API
    prompt JSON (string-keyed node objects with ``class_type`` and a
    mapping-valued ``inputs``). Returns ``saved_ui_workflow`` for documents
    with a top-level ``nodes`` array (the editable graph format). Returns
    ``unknown`` otherwise.
    """
    if not isinstance(document, dict):
        return "unknown"
    if _looks_like_api_prompt(document):
        return "api_prompt"
    if isinstance(document.get("nodes"), list):
        return "saved_ui_workflow"
    return "unknown"


def _looks_like_api_prompt(document: dict[str, Any]) -> bool:
    """Validate a credible API prompt structure.

    API prompt JSON is execution-oriented: every top-level entry is a
    string-keyed node object containing ``class_type`` (a non-empty string)
    and ``inputs`` (a mapping/dict). Empty documents, non-dict values,
    missing or non-string ``class_type``, missing or non-mapping ``inputs``,
    and mixed metadata with non-string keys are all handled conservatively
    and return False.
    """
    if not isinstance(document, dict) or not document:
        return False
    for key, value in document.items():
        if not isinstance(key, str):
            return False
        if not isinstance(value, dict):
            return False
        class_type = value.get("class_type")
        if not isinstance(class_type, str) or not class_type:
            return False
        inputs = value.get("inputs")
        if not isinstance(inputs, dict):
            return False
    return True
