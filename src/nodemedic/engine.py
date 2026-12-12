"""Initial structural validation rules."""

from nodemedic.diagnostics import error, warning
from nodemedic.models import Diagnostic, ParsedWorkflow


def analyze_workflow(workflow: ParsedWorkflow) -> list[Diagnostic]:
    """Run the initial node and link checks against a parsed workflow."""
    findings: list[Diagnostic] = []
    file_path = str(workflow.file_path)
    raw_nodes = workflow.source.get("nodes", [])

    seen_node_ids: set[str | int] = set()
    valid_node_ids: set[str | int] = set()
    for index, raw_node in enumerate(raw_nodes):
        if not isinstance(raw_node, dict):
            findings.append(error(
                "NM101", "Invalid node entry",
                f"Node entry at index {index} is not an object.", file_path,
                json_path=f"$.nodes[{index}]",
                remediation="Replace the entry with a valid ComfyUI node object or remove it.",
            ))
            continue
        node_id = raw_node.get("id")
        if not isinstance(node_id, (str, int)) or isinstance(node_id, bool):
            findings.append(error(
                "NM201", "Invalid node ID",
                f"Node at index {index} has a missing or invalid ID.", file_path,
                json_path=f"$.nodes[{index}].id",
                remediation="Ensure every node has a string or integer ID.",
            ))
            continue
        if node_id in seen_node_ids:
            findings.append(error(
                "NM201", "Duplicate node ID",
                f"Node ID {node_id!r} appears more than once.", file_path,
                json_path=f"$.nodes[{index}].id", node_id=node_id,
                remediation="Assign each workflow node a unique ID.",
            ))
        seen_node_ids.add(node_id)
        valid_node_ids.add(node_id)
        if not isinstance(raw_node.get("type"), str) or not raw_node.get("type"):
            findings.append(warning(
                "NM202", "Missing node type",
                f"Node {node_id!r} has no non-empty string type.", file_path,
                json_path=f"$.nodes[{index}].type", node_id=node_id,
                remediation="Check whether the workflow was saved with complete node metadata.",
            ))

    raw_links = workflow.source.get("links", [])
    seen_link_ids: set[str | int] = set()
    for index, raw_link in enumerate(raw_links):
        path = f"$.links[{index}]"
        if not isinstance(raw_link, list) or len(raw_link) != 6:
            findings.append(error(
                "NM301", "Malformed workflow link",
                f"Link entry at index {index} must be an array of six values.",
                file_path, json_path=path,
                remediation="Re-save the workflow in ComfyUI or inspect the malformed link.",
            ))
            continue
        link_id, origin_id, origin_slot, target_id, target_slot, _link_type = raw_link
        if not isinstance(link_id, (str, int)) or isinstance(link_id, bool):
            findings.append(error("NM301", "Invalid link ID",
                f"Link at index {index} has an invalid ID.", file_path,
                json_path=f"{path}[0]"))
            continue
        if link_id in seen_link_ids:
            findings.append(error(
                "NM304", "Duplicate link ID",
                f"Link ID {link_id!r} appears more than once.", file_path,
                json_path=f"{path}[0]", link_id=link_id,
                remediation="Ensure each workflow link has a unique ID.",
            ))
        seen_link_ids.add(link_id)

        if not isinstance(origin_id, (str, int)) or isinstance(origin_id, bool):
            findings.append(error("NM301", "Invalid link source",
                f"Link {link_id!r} has an invalid source node ID.", file_path,
                json_path=f"{path}[1]", link_id=link_id))
        elif origin_id not in valid_node_ids:
            findings.append(error(
                "NM302", "Missing source node",
                f"Link {link_id!r} references missing source node {origin_id!r}.",
                file_path, json_path=f"{path}[1]", link_id=link_id,
                remediation="Restore the source node or remove the broken connection.",
            ))

        if not isinstance(target_id, (str, int)) or isinstance(target_id, bool):
            findings.append(error("NM301", "Invalid link target",
                f"Link {link_id!r} has an invalid target node ID.", file_path,
                json_path=f"{path}[3]", link_id=link_id))
        elif target_id not in valid_node_ids:
            findings.append(error(
                "NM302", "Missing target node",
                f"Link {link_id!r} references missing target node {target_id!r}.",
                file_path, json_path=f"{path}[3]", link_id=link_id,
                remediation="Restore the target node or remove the broken connection.",
            ))

        for slot_index, slot_value, label in (
            (2, origin_slot, "source"), (4, target_slot, "target")
        ):
            if not isinstance(slot_value, int) or isinstance(slot_value, bool) or slot_value < 0:
                findings.append(warning(
                    "NM303", "Invalid connection slot",
                    f"Link {link_id!r} has an invalid {label} slot index.",
                    file_path, json_path=f"{path}[{slot_index}]", link_id=link_id,
                    remediation="Inspect the connection and its node slot definitions.",
                ))

    return findings
