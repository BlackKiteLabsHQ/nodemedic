"""Static validation for ComfyUI workflow graphs and nested subgraphs."""

import time
from uuid import UUID

from nodemedic.diagnostics import error, warning
from nodemedic.models import Diagnostic, ParsedWorkflow


_BOUNDARY_NODE_IDS = {-10, -20}
MAX_ANALYSIS_SECONDS = 15.0


class AnalysisLimitError(Exception):
    """Raised when analysis exceeds its fixed wall-clock budget."""


def _check_deadline(deadline):
    if time.monotonic() > deadline:
        raise AnalysisLimitError(
            f"Workflow analysis exceeded the {MAX_ANALYSIS_SECONDS:.0f}-second time limit."
        )


def _is_identifier(value):
    return isinstance(value, (str, int)) and not isinstance(value, bool)


def _canonical_guid(value):
    """Return the canonical UUID spelling, or None for non-UUID values."""
    if not isinstance(value, str):
        return None
    try:
        return str(UUID(value))
    except ValueError:
        return None


def _looks_like_guid(value):
    return _canonical_guid(value) is not None


def _index_definitions(raw_definitions):
    """Index the first definition for each canonical UUID deterministically."""
    if not isinstance(raw_definitions, list):
        return {}
    index = {}
    for item in raw_definitions:
        if not isinstance(item, dict):
            continue
        definition_id = _canonical_guid(item.get("id"))
        if definition_id is not None:
            index.setdefault(definition_id, item)
    return index


def _definition_scope(inherited, sibling_index, definition):
    """Build a definition scope including parent, siblings, and nested children."""
    scope = dict(inherited)
    scope.update(sibling_index)
    nested = definition.get("definitions", {})
    if isinstance(nested, dict):
        scope.update(_index_definitions(nested.get("subgraphs", [])))
    return scope


def analyze_workflow(workflow: ParsedWorkflow) -> list[Diagnostic]:
    """Validate the root graph and all reachable nested subgraph definitions.

    Parser/engine boundary contract:
      * parser.load_workflow is the hard acceptance gate (CLI exit 3). It rejects
        documents that are not even a workflow: root must be a dict, 'nodes' must
        be a list, 'links' must be a list or null (null defaults to []). Anything
        it returns has passed this gate.
      * analyze_workflow is the diagnostic layer (CLI exit 1). It re-validates
        structure on the raw source (defensive for direct calls) and reports
        per-code diagnostics for problems within an accepted workflow. A missing
        or null 'links' value in any graph scope defaults to an empty list.

    The two layers never overlap: the parser decides *acceptance*, the engine
    decides *diagnostics*.
    """
    findings: list[Diagnostic] = []
    deadline = time.monotonic() + MAX_ANALYSIS_SECONDS
    _validate_graph(
        workflow.source, "$", str(workflow.file_path), findings,
        is_definition=False, definition_stack=(),
        definition_index=_index_definitions(workflow.definitions.get("subgraphs", [])),
        visited_definitions=set(),
        seen_node_ids=set(),
        seen_link_ids=set(), deadline=deadline,
    )
    return findings


def _validate_graph(graph, graph_path, file_path, findings, *, is_definition,
                    definition_stack, definition_index, visited_definitions,
                    seen_node_ids, seen_link_ids, deadline):
    _check_deadline(deadline)
    raw_nodes = graph.get("nodes", [])
    raw_links = graph.get("links")
    if raw_links is None:
        raw_links = []
    if not isinstance(raw_nodes, list):
        findings.append(error(
            "NM402" if is_definition else "NM101", "Invalid graph nodes",
            "Graph nodes must be an array.", file_path,
            json_path=f"{graph_path}.nodes",
        ))
        return
    if not isinstance(raw_links, list):
        findings.append(error(
            "NM402" if is_definition else "NM101", "Invalid graph links",
            "Graph links must be an array.", file_path,
            json_path=f"{graph_path}.links",
        ))
        return

    nodes_by_id = {}
    for index, node in enumerate(raw_nodes):
        _check_deadline(deadline)
        node_path = f"{graph_path}.nodes[{index}]"
        if not isinstance(node, dict):
            findings.append(error(
                "NM101", "Invalid node entry",
                f"Node entry at index {index} is not an object.", file_path,
                json_path=node_path,
                remediation="Replace the entry with a valid ComfyUI node object or remove it.",
            ))
            continue
        node_id = node.get("id")
        if not _is_identifier(node_id):
            findings.append(error(
                "NM203", "Invalid node ID",
                f"Node at index {index} has a missing or invalid ID.", file_path,
                json_path=f"{node_path}.id",
                remediation="Ensure every node has a string or integer ID.",
            ))
            continue
        if node_id in nodes_by_id:
            findings.append(error(
                "NM201", "Duplicate node ID",
                f"Node ID {node_id!r} appears more than once in this graph.",
                file_path, json_path=f"{node_path}.id", node_id=node_id,
                remediation="Assign each node in this graph a unique ID.",
            ))
            continue
        if node_id in seen_node_ids:
            findings.append(error(
                "NM201", "Duplicate node ID across graph scopes",
                f"Node ID {node_id!r} is reused in another graph definition.",
                file_path, json_path=f"{node_path}.id", node_id=node_id,
                remediation="Assign node IDs that are unique throughout the workflow and its subgraphs.",
            ))
        seen_node_ids.add(node_id)
        nodes_by_id[node_id] = (node, node_path)
        node_type = node.get("type")
        if not isinstance(node_type, str) or not node_type:
            findings.append(warning(
                "NM202", "Missing node type",
                f"Node {node_id!r} has no non-empty string type.", file_path,
                json_path=f"{node_path}.type", node_id=node_id,
                remediation="Check whether the workflow was saved with complete node metadata.",
            ))
        for field in ("inputs", "outputs"):
            slots = node.get(field, [])
            if slots is None:
                continue
            if not isinstance(slots, list):
                findings.append(error(
                    "NM103", "Invalid node slot metadata",
                    f"Node {node_id!r} has a non-array {field} collection.",
                    file_path, json_path=f"{node_path}.{field}", node_id=node_id,
                ))
            else:
                for slot_index, slot in enumerate(slots):
                    _check_deadline(deadline)
                    if not isinstance(slot, dict):
                        findings.append(error(
                            "NM103", "Invalid node slot entry",
                            f"Node {node_id!r} has a non-object {field} entry.",
                            file_path, json_path=f"{node_path}.{field}[{slot_index}]",
                            node_id=node_id,
                        ))

    valid_ids = set(nodes_by_id)
    if is_definition:
        # ComfyUI graph-boundary pseudo-nodes are not serialized in nodes[].
        valid_ids.update(_BOUNDARY_NODE_IDS)

    links_by_id = {}
    for index, link in enumerate(raw_links):
        _check_deadline(deadline)
        link_path = f"{graph_path}.links[{index}]"
        if isinstance(link, list) and len(link) == 6:
            normalized_link = tuple(link)
            field_paths = ("[0]", "[1]", "[2]", "[3]", "[4]", "[5]")
        elif is_definition and isinstance(link, dict):
            # Current ComfyUI subgraph definitions serialize links as objects,
            # while root-graph links remain six-element arrays.
            link_fields = (
                "id", "origin_id", "origin_slot", "target_id", "target_slot", "type"
            )
            if not all(field in link for field in link_fields):
                findings.append(error(
                    "NM301", "Malformed workflow link",
                    f"Subgraph link object at index {index} is missing one or more "
                    "required fields (id, origin_id, origin_slot, target_id, target_slot, type).",
                    file_path, json_path=link_path,
                    remediation="Re-save the workflow in ComfyUI or inspect the malformed link object.",
                ))
                continue
            normalized_link = tuple(link[field] for field in link_fields)
            field_paths = tuple(f".{field}" for field in link_fields)
        else:
            expected = "a six-value array or subgraph link object" if is_definition else "a six-value array"
            findings.append(error(
                "NM301", "Malformed workflow link",
                f"Link entry at index {index} must be {expected}.",
                file_path, json_path=link_path,
                remediation="Re-save the workflow in ComfyUI or inspect the malformed link.",
            ))
            continue

        link_id, origin_id, origin_slot, target_id, target_slot, link_type = normalized_link
        if not _is_identifier(link_id):
            findings.append(error(
                "NM301", "Invalid link ID", "Link has an invalid ID.",
                file_path, json_path=f"{link_path}{field_paths[0]}",
            ))
            continue
        if link_type is not None and not isinstance(link_type, str):
            findings.append(error(
                "NM301", "Invalid link type",
                f"Link {link_id!r} has a non-string type field "
                f"(expected a string or null per the ComfyUI link format).",
                file_path, json_path=f"{link_path}{field_paths[5]}", link_id=link_id,
            ))
        if link_id in links_by_id:
            findings.append(error(
                "NM304", "Duplicate link ID",
                f"Link ID {link_id!r} appears more than once in this graph.",
                file_path, json_path=f"{link_path}{field_paths[0]}", link_id=link_id,
                remediation="Ensure each workflow link has a unique ID.",
            ))
            continue
        if link_id in seen_link_ids:
            findings.append(error(
                "NM304", "Duplicate link ID across graph scopes",
                f"Link ID {link_id!r} is reused in another graph definition.",
                file_path, json_path=f"{link_path}{field_paths[0]}", link_id=link_id,
                remediation="Assign link IDs that are unique throughout the workflow and its subgraphs.",
            ))
        seen_link_ids.add(link_id)
        links_by_id[link_id] = normalized_link

        for node_id, slot, slot_field, label, tuple_index in (
            (origin_id, origin_slot, "outputs", "source", 2),
            (target_id, target_slot, "inputs", "target", 4),
        ):
            node_field_index = 1 if label == "source" else 3
            if not _is_identifier(node_id):
                findings.append(error(
                    "NM301", f"Invalid link {label}",
                    f"Link {link_id!r} has an invalid {label} node ID.",
                    file_path, json_path=f"{link_path}{field_paths[node_field_index]}",
                    link_id=link_id,
                ))
                continue
            if node_id not in valid_ids:
                findings.append(error(
                    "NM302", f"Missing {label} node",
                    f"Link {link_id!r} references missing {label} node {node_id!r}.",
                    file_path, json_path=f"{link_path}{field_paths[node_field_index]}",
                    link_id=link_id,
                    remediation="Restore the referenced node or remove the broken connection.",
                ))
                continue
            if not isinstance(slot, int) or isinstance(slot, bool) or slot < 0:
                findings.append(warning(
                    "NM303", "Invalid connection slot",
                    f"Link {link_id!r} has an invalid {label} slot index.",
                    file_path, json_path=f"{link_path}{field_paths[tuple_index]}",
                    link_id=link_id,
                ))
                continue
            node_record = nodes_by_id.get(node_id)
            if node_record:
                node, _node_path = node_record
                slots = node.get(slot_field)
                if isinstance(slots, list) and slot >= len(slots):
                    findings.append(warning(
                        "NM303", "Connection slot out of range",
                        f"Link {link_id!r} references {label} slot {slot}, but node "
                        f"{node_id!r} has {len(slots)} {slot_field}.",
                        file_path, json_path=f"{link_path}{field_paths[tuple_index]}",
                        node_id=node_id, link_id=link_id,
                    ))

    _validate_node_link_references(nodes_by_id, links_by_id, file_path, findings, deadline)
    _validate_link_endpoints_against_node_slots(
        nodes_by_id, links_by_id, file_path, findings, deadline
    )

    raw_definitions = graph.get("definitions", {})
    if raw_definitions is None:
        raw_definitions = {}
    if not isinstance(raw_definitions, dict):
        findings.append(error(
            "NM402", "Invalid subgraph definitions",
            "The graph definitions value must be an object.",
            file_path, json_path=f"{graph_path}.definitions",
        ))
        return
    child_definitions = raw_definitions.get("subgraphs", [])
    if child_definitions is None:
        child_definitions = []
    if not isinstance(child_definitions, list):
        findings.append(error(
            "NM402", "Invalid subgraph definitions",
            "definitions.subgraphs must be an array.",
            file_path, json_path=f"{graph_path}.definitions.subgraphs",
        ))
        child_definitions = []
    child_index = _index_definitions(child_definitions)
    seen_definition_ids = set()
    for index, definition in enumerate(child_definitions):
        _check_deadline(deadline)
        if not isinstance(definition, dict) or not _looks_like_guid(definition.get("id")):
            findings.append(error(
                "NM402", "Invalid subgraph definition",
                "Each subgraph definition must be an object with a UUID ID.",
                file_path, json_path=f"{graph_path}.definitions.subgraphs[{index}]",
            ))
            continue
        definition_id = _canonical_guid(definition["id"])
        if definition_id in seen_definition_ids:
            findings.append(error(
                "NM402", "Duplicate subgraph definition ID",
                f"Subgraph definition ID {definition_id!r} appears more than once.",
                file_path, json_path=f"{graph_path}.definitions.subgraphs[{index}].id",
            ))
        seen_definition_ids.add(definition_id)

    for node_id, (node, node_path) in nodes_by_id.items():
        _check_deadline(deadline)
        node_type = node.get("type")
        if not _looks_like_guid(node_type):
            continue
        canonical_node_type = _canonical_guid(node_type)
        if canonical_node_type in definition_stack:
            findings.append(error(
                "NM404", "Recursive subgraph reference",
                f"Subgraph definition {node_type!r} recursively references itself.",
                file_path, json_path=f"{node_path}.type", node_id=node_id,
                remediation="Break the recursive subgraph reference.",
            ))
            continue
        definition = definition_index.get(canonical_node_type)
        if definition is None:
            code = "NM403" if is_definition else "NM401"
            findings.append(error(
                code, "Missing subgraph definition",
                f"Subgraph instance node {node_id!r} references definition {node_type!r}, "
                "but that definition is not present in this graph scope.",
                file_path, json_path=f"{node_path}.type", node_id=node_id,
                remediation="Restore the matching subgraph definition or correct the instance type ID.",
            ))
            continue
        if id(definition) in visited_definitions:
            continue
        visited_definitions.add(id(definition))
        if (
            not isinstance(definition.get("nodes"), list)
            or (
                definition.get("links") is not None
                and not isinstance(definition.get("links"), list)
            )
            or not isinstance(definition.get("inputNode"), dict)
            or not isinstance(definition.get("outputNode"), dict)
        ):
            findings.append(error(
                "NM402", "Invalid subgraph definition",
                f"Subgraph definition {node_type!r} must contain nodes and links arrays plus inputNode and outputNode objects.",
                file_path, json_path=f"{graph_path}.definitions.subgraphs",
                node_id=node_id,
            ))
            continue
        _validate_graph(
            definition, f"{graph_path}.definitions.subgraphs[{node_type}]",
            file_path, findings, is_definition=True,
            definition_stack=definition_stack + (canonical_node_type,),
            definition_index=_definition_scope(definition_index, child_index, definition),
            visited_definitions=visited_definitions,
            seen_node_ids=seen_node_ids,
            seen_link_ids=seen_link_ids, deadline=deadline,
        )

    # Validate definitions even when no instance node currently uses them.
    for definition in child_definitions:
        _check_deadline(deadline)
        if not isinstance(definition, dict):
            continue
        definition_id = _canonical_guid(definition.get("id"))
        if definition_id is None or id(definition) in visited_definitions:
            continue
        visited_definitions.add(id(definition))
        if (
            not isinstance(definition.get("nodes"), list)
            or (
                definition.get("links") is not None
                and not isinstance(definition.get("links"), list)
            )
            or not isinstance(definition.get("inputNode"), dict)
            or not isinstance(definition.get("outputNode"), dict)
        ):
            findings.append(error(
                "NM402", "Invalid subgraph definition",
                f"Subgraph definition {definition_id!r} must contain nodes and links arrays plus inputNode and outputNode objects.",
                file_path, json_path=f"{graph_path}.definitions.subgraphs",
            ))
            continue
        _validate_graph(
            definition, f"{graph_path}.definitions.subgraphs[{definition_id}]",
            file_path, findings, is_definition=True,
            definition_stack=definition_stack + (definition_id,),
            definition_index=_definition_scope(definition_index, child_index, definition),
            visited_definitions=visited_definitions,
            seen_node_ids=seen_node_ids,
            seen_link_ids=seen_link_ids, deadline=deadline,
        )


def _validate_node_link_references(nodes_by_id, links_by_id, file_path, findings, deadline):
    for node_id, (node, node_path) in nodes_by_id.items():
        _check_deadline(deadline)
        inputs = node.get("inputs")
        if isinstance(inputs, list):
            for slot_index, slot in enumerate(inputs):
                _check_deadline(deadline)
                if not isinstance(slot, dict) or slot.get("link") is None:
                    continue
                link_id = slot.get("link")
                if not _is_identifier(link_id):
                    findings.append(error(
                        "NM301", "Invalid link reference",
                        f"Node {node_id!r} input slot {slot_index} references a "
                        f"malformed link id {link_id!r}.",
                        file_path, json_path=f"{node_path}.inputs[{slot_index}].link",
                        node_id=node_id,
                    ))
                    continue
                link = links_by_id.get(link_id)
                if link is None or link[3] != node_id or link[4] != slot_index:
                    findings.append(warning(
                        "NM305", "Inconsistent input link reference",
                        f"Node {node_id!r} input slot {slot_index} references link "
                        f"{link_id!r}, but the graph link collection does not agree.",
                        file_path, json_path=f"{node_path}.inputs[{slot_index}].link",
                        node_id=node_id, link_id=link_id,
                    ))
        outputs = node.get("outputs")
        if isinstance(outputs, list):
            for slot_index, slot in enumerate(outputs):
                _check_deadline(deadline)
                if not isinstance(slot, dict):
                    continue
                refs = slot.get("links")
                if refs is None:
                    continue
                if not isinstance(refs, list):
                    findings.append(error(
                        "NM103", "Invalid output link references",
                        f"Node {node_id!r} output slot {slot_index} links must be an array.",
                        file_path, json_path=f"{node_path}.outputs[{slot_index}].links",
                        node_id=node_id,
                    ))
                    continue
                for link_id in refs:
                    _check_deadline(deadline)
                    if not _is_identifier(link_id):
                        findings.append(error(
                            "NM301", "Invalid link reference",
                            f"Node {node_id!r} output slot {slot_index} references a "
                            f"malformed link id {link_id!r}.",
                            file_path, json_path=f"{node_path}.outputs[{slot_index}].links",
                            node_id=node_id,
                        ))
                        continue
                    link = links_by_id.get(link_id)
                    if link is None or link[1] != node_id or link[2] != slot_index:
                        findings.append(warning(
                            "NM305", "Inconsistent output link reference",
                            f"Node {node_id!r} output slot {slot_index} references link "
                            f"{link_id!r}, but the graph link collection does not agree.",
                            file_path, json_path=f"{node_path}.outputs[{slot_index}].links",
                            node_id=node_id, link_id=link_id,
                        ))


def _validate_link_endpoints_against_node_slots(nodes_by_id, links_by_id, file_path, findings, deadline):
    """Check graph links against explicit per-node input/output link references."""
    for link_id, link in links_by_id.items():
        _check_deadline(deadline)
        _link_id, origin_id, origin_slot, target_id, target_slot, _link_type = link
        source_record = nodes_by_id.get(origin_id)
        if source_record and isinstance(origin_slot, int) and not isinstance(origin_slot, bool):
            source, source_path = source_record
            outputs = source.get("outputs")
            if isinstance(outputs, list) and 0 <= origin_slot < len(outputs):
                slot = outputs[origin_slot]
                if isinstance(slot, dict) and isinstance(slot.get("links"), list):
                    if link_id not in slot["links"]:
                        findings.append(warning(
                            "NM305", "Missing node output link reference",
                            f"Graph link {link_id!r} is absent from node {origin_id!r} "
                            f"output slot {origin_slot}.",
                            file_path,
                            json_path=f"{source_path}.outputs[{origin_slot}].links",
                            node_id=origin_id, link_id=link_id,
                        ))
        target_record = nodes_by_id.get(target_id)
        if target_record and isinstance(target_slot, int) and not isinstance(target_slot, bool):
            target, target_path = target_record
            inputs = target.get("inputs")
            if isinstance(inputs, list) and 0 <= target_slot < len(inputs):
                slot = inputs[target_slot]
                if isinstance(slot, dict) and "link" in slot and slot.get("link") != link_id:
                    findings.append(warning(
                        "NM305", "Inconsistent node input link reference",
                        f"Graph link {link_id!r} targets node {target_id!r} input slot "
                        f"{target_slot}, but that slot references {slot.get('link')!r}.",
                        file_path,
                        json_path=f"{target_path}.inputs[{target_slot}].link",
                        node_id=target_id, link_id=link_id,
                    ))
