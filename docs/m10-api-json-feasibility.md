# NodeMedic M10-C — API Prompt JSON Feasibility

**Milestone:** M10 — v0.2 corrective, compatibility and offline distribution
**Work package:** M10-C (P1 / conditional) — API prompt JSON feasibility
**Branch:** feature/m10-v0.2-planning
**Status:** Complete — API prompt analysis is deferred to the v0.3 backlog; no API analysis is a v0.2 deliverable.

## 1. Decision

**API prompt JSON analysis is deferred to the v0.3 release backlog and is excluded from v0.2.**

The format is correctly detected and classified as `api_prompt` by the parser, and rejected as unsupported input (CLI exit code 3) with the v0.1 error message. No API prompt analysis, validation, or diagnostic support is implemented in v0.2.

Rationale: API prompt JSON and saved UI workflow JSON are fundamentally different data models. Supporting API prompts reliably would require a separate parser, a separate validation engine, distinct diagnostic semantics, and its own regression suite — disproportionate to the v0.2 scope and risk profile. The existing UI workflow support remains intact and unchanged.

## 2. API prompt format research

### 2.1 Source

Research based on authoritative ComfyUI documentation and publicly available API format specifications (docs.comfy.org development API docs, comfyui-mcp skill reference). No ComfyUI installation, model download, or workflow execution was performed. The existing fixture `tests/fixtures/workflows/unsupported/api_format.json` was used as a permission-cleared example of API prompt structure.

### 2.2 API prompt structure

Example (from `tests/fixtures/workflows/unsupported/api_format.json`):

```json
{
  "2": {
    "inputs": {"ckpt_name": "DreamShaper_8_pruned.safetensors"},
    "class_type": "CheckpointLoaderSimple",
    "_meta": {"title": "Load Checkpoint", "cnr_id": "comfy-core", "ver": "0.46.0"}
  },
  "4": {
    "inputs": {
      "seed": 891847539096612,
      "model": ["2", 0],
      "positive": ["7", 0],
      "negative": ["8", 0],
      "latent_image": ["3", 0]
    },
    "class_type": "KSampler"
  }
}
```

### 2.3 Format comparison

| Aspect | Saved UI workflow | API prompt JSON |
|---|---|---|
| Top-level structure | Object with `nodes` array, `links` array, optional `definitions` | Object with string-keyed node IDs mapping to node objects |
| Node identification | `id` field (string or int) | JSON object key (string, guaranteed unique by JSON spec) |
| Node type | `type` field (string) | `class_type` field (string) |
| Inputs/outputs | `inputs` array of slot objects; `outputs` array | `inputs` mapping of name → value or `["sourceNodeId", slotIndex]` connection |
| Connections | Separate `links` array: `[id, origin_id, origin_slot, target_id, target_slot, link_type]` | Embedded in `inputs` values as 2-element arrays `["sourceNodeId", outputIndex]` |
| Widget values | `widgets_values` array + `widgets_values_named` mapping | Mixed into `inputs` mapping alongside connections |
| Position/layout | `pos`, `size`, `flags`, `order`, `mode` per node | Absent |
| Groups | `groups` array at root | Absent |
| Subgraphs | `definitions.subgraphs` array with nested subgraph instances | Absent (subgraphs are expanded/flattened in API format) |
| Metadata | Root `config`, `extra`, `version`, `revision` | Optional `_meta` per node |
| Format detection | Top-level `nodes` is a list | String-keyed entries with `class_type` + `inputs` mapping |

### 2.4 Diagnostic mapping analysis

NodeMedic's existing diagnostic codes (NM101–NM404) are defined around the saved UI workflow data model:

| Code | Meaning | UI format basis | API format equivalent | Feasible without rewrite? |
|---|---|---|---|---|
| NM101 | Invalid graph node collection | `nodes` not a list | No `nodes` key at all | No — different structure |
| NM103 | Invalid slot metadata | `inputs`/`outputs` not arrays | `inputs` is a dict | No — different structure |
| NM201 | Duplicate node ID | Duplicate `id` values | JSON object keys unique by spec | N/A — guaranteed unique |
| NM202 | Missing/invalid node type | Missing/invalid `type` | Missing/invalid `class_type` | Yes, with field mapping |
| NM203 | Missing/invalid node ID | Missing/invalid `id` | Key is node ID | Yes, with key-as-ID interpretation |
| NM301 | Malformed link | Non-6-element link entry | No explicit `links` array | No — different structure |
| NM302 | Missing referenced node | Link target doesn't exist | Input references non-existent node ID | Yes, with input-reference validation |
| NM303 | Invalid slot index | Negative slot index | Invalid output index | Yes, with input-reference validation |
| NM304 | Duplicate link ID | Duplicate link ID | No link IDs | N/A |
| NM305 | Link/reference disagreement | Node-side link disagrees with link collection | Input references disagree implicitly | Partially — different data model |
| NM401–404 | Subgraph issues | `definitions.subgraphs` | No subgraphs in API format | N/A |

### 2.5 Engine compatibility analysis

The existing engine (`src/nodemedic/engine.py`) operates on:

- `ParsedWorkflow` with `nodes: tuple[WorkflowNode]` and `links: tuple[WorkflowLink]`
- `WorkflowNode.inputs` as a tuple of raw slot objects (from the `inputs` array)
- `WorkflowLink` with 6 fixed fields matching the ComfyUI link array format
- `definitions` for subgraph resolution
- `_validate_graph()` reads `graph["nodes"]` and `graph["links"]` directly

API prompt JSON has none of these structures:
- No `nodes` array → engine's `_validate_graph` would find no nodes
- No `links` array → engine's link validation would find no links
- No subgraph definitions → NM401–NM404 not applicable
- Connections embedded in `inputs` → engine has no logic to extract and validate them from a mapping

Supporting API prompts would require either:
1. **A conversion layer** that transforms API prompt format into the internal UI-format model (synthesizing a `nodes` array and `links` array from input references), or
2. **A separate engine path** that validates the API format's data model directly.

Both approaches introduce significant complexity and risk of semantic mismatch.

## 3. Reusable vs non-reusable logic

### Reusable (concepts, not code)

| Concept | Reusability |
|---|---|
| Node type validation (`class_type` ↔ `type`) | High — same validation semantics |
| Node ID existence checking | High — same semantics, different source (JSON keys vs `id` field) |
| Connection/reference target existence | Medium — same concept, different extraction (input values vs `links` array) |
| Slot/index range validation | Medium — same concept, different source |
| Severity levels, diagnostic structure, report format | High — reusable as-is |

### Not reusable (code or structure)

| Component | Reason |
|---|---|
| Parser acceptance gate (`nodes` list, `links` list) | API format has neither |
| `WorkflowNode.inputs` as tuple of slot objects | API format `inputs` is a mapping |
| `WorkflowLink` with 6 fixed fields | API format has no explicit link objects |
| `_validate_graph()` reading `graph["nodes"]` / `graph["links"]` | Keys don't exist in API format |
| Subgraph resolution (NM401–NM404) | API format has no subgraph definitions |
| Link ID validation (NM301, NM304) | API format has no link IDs |

## 4. Required changes for implementation (if approved)

If API prompt support were to be implemented in a future release, the following would be required:

1. **Separate parser module** — parse API prompt JSON without routing through the UI workflow parser
2. **Intermediate model** — convert API format nodes and input references into a graph model the engine can validate, or build a separate engine path
3. **Connection extraction** — walk `inputs` mapping, identify `["nodeId", slotIndex]` arrays as connections, validate target node existence
4. **Format boundary** — explicit CLI flag or unambiguous detection; never auto-route API data through UI parsing
5. **Diagnostic codes** — reuse NM202/NM203/NM302/NM303 where applicable; new codes for API-specific conditions (e.g., malformed connection array)
6. **Fixtures** — valid API prompts, invalid API prompts, edge cases (empty inputs, missing class_type, non-dict inputs values), cross-format negative tests
7. **Regression suite** — meaningful API prompt-specific tests separate from UI workflow tests

## 5. Risks and limitations

| Risk | Impact | Mitigation |
|---|---|---|
| Semantic mismatch between UI and API diagnostics | Misleading or incorrect diagnostics | Keep diagnostic codes distinct; document API-specific semantics |
| Conversion layer bugs | False positives/negatives | Extensive fixture coverage required |
| Schedule/risk disproportionate | Delays other M10 work | Defer to the separately planned v0.3 backlog |
| Subgraph absence in API format | Some UI diagnostics not applicable | Document which diagnostics apply to API format |

## 6. Recommendation

**Defer API prompt JSON analysis to v0.3; do not implement it in v0.2.**

Reasons:

1. **Architectural separation required.** API prompt JSON cannot be parsed by the existing UI workflow parser. A separate parser, model, and engine path would be needed — significant new code surface area.

2. **No v0.1 regression risk.** Deferring means zero impact on existing saved UI workflow compatibility, JSON report contract, or diagnostic stability.

3. **P1 / conditional priority.** M10-C is explicitly conditional: "If semantics are insufficient or schedule/risk is disproportionate, defer API support and document why."

4. **Safe rejection already implemented.** The parser already detects `api_prompt` format and rejects it with a controlled error (exit code 3), so users get a clear signal rather than silent misinterpretation.

5. **Future path preserved.** The format detection infrastructure (`_detect_format()`, `_looks_like_api_prompt()`, `WorkflowInputError.format`, `format` field in reports) is in place and ready for a future implementation.

## 7. What remains in v0.2

- API prompt JSON is **detected** as `api_prompt` format
- API prompt JSON is **rejected** as unsupported input (exit code 3)
- The v0.1 error message is preserved: `"Not a supported ComfyUI UI workflow: expected a top-level 'nodes' array."`
- No API prompt analysis, validation, or diagnostic support in v0.2; any future proposal belongs to the v0.3 backlog
- All existing saved UI workflow support is unchanged

## 8. Related documents

- `docs/m10-plan.md` — M10 specification (section 3.1 input-format policy, work package M10-C)
- `docs/m10-format-compatibility.md` — Saved UI workflow format compatibility (M10-B)
- `docs/m10-json-contract.md` — JSON report and diagnostic compatibility (M10-E)
- `docs/diagnostics.md` — NM101–NM404 diagnostic reference
