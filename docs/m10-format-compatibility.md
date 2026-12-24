# NodeMedic M10-B — ComfyUI Saved UI Workflow Format Compatibility

**Milestone:** M10 — v0.2 corrective, compatibility and offline distribution
**Work package:** M10-B (P0) — ComfyUI saved UI workflow compatibility
**Branch:** feature/m10-v0.2-planning
**Status as of 2026-12-24:** Seven maintainer-authored synthetic fixtures and the M9 synthetic corpus form the deterministic regression basis. Nine mixed-origin supplementary samples were checked locally; the observed subgraph-link variation is covered by regression tests and passed exact-head push and PR CI on historical candidate `e9922254`. The post-audit candidate a581f699 passed exact-head push and PR test, packaging and standalone CI. M10-A/G/J owner and independent-review gates remain open. Broader ComfyUI-version compatibility and independent expected-result review remain open because provenance/version details and independent labels are incomplete.

## 1. Supported format

| Item | Value |
|---|---|
| Primary format | Saved ComfyUI UI workflow JSON |
| Format identifier | `saved_ui_workflow` |
| Detection order | `api_prompt` checked first, then `saved_ui_workflow`, then `unknown` |
| Parser acceptance gate | Root must be a dict; `nodes` must be a list; `links` must be a list or null |
| Parser rejection | Non-dict root, missing/non-list `nodes`, non-list `links` (exit code 3) |
| API prompt JSON | Outside v0.2; heuristically classified as `api_prompt` and rejected as unsupported input (exit code 3) |

## 2. Format detection

NodeMedic classifies the input format during parsing, *before* acceptance checks, and reports it in the JSON report:

- **`api_prompt`** — document has string-keyed entries where each value is a dict with non-empty string `class_type` and dict `inputs`. Heuristically classified and rejected as unsupported input. API analysis is deferred to the v0.3 backlog; M10-C is a completed deferral, not an implementation task.
- **`saved_ui_workflow`** — document has a top-level `nodes` array (and is not `api_prompt`). Accepted and analyzed.
- **`unknown`** — document matches neither pattern. Rejected as unsupported input.

The format is reported as an additive `format` field at the top level of single-file reports and per-file in batch reports. This does not change the existing JSON report contract — it is additive only.

## 3. Supported UI workflow structures (synthetic coverage only)

The following structures are handled by the parser and engine. Coverage includes **seven synthetic fixtures** created for M10-B and an exploratory mixed-origin supplementary set of nine saved-workflow files. The exploratory corpus exposed object-form links inside subgraph definitions. Its upstream provenance, exact export versions and redistribution permissions have not been independently documented, and expected results have not been independently reviewed. Do not interpret this section as a claim of broad ComfyUI-version compatibility.

The parser reads only `nodes`, `links`, and `definitions`. All other root-level fields are ignored safely.

### Node structure

| Field | Type | Required | Handling |
|---|---|---|---|
| `id` | string or int | Yes | Validated as identifier; invalid → NM203 |
| `type` | string | No (warning if missing) | Validated as non-empty string; missing → NM202 warning |
| `pos` | any | No | Tolerated, not validated |
| `size` | any | No | Tolerated, not validated |
| `flags` | any | No | Tolerated, not validated |
| `order` | any | No | Tolerated, not validated |
| `mode` | any | No | Tolerated, not validated |
| `inputs` | array | No | Must be array if present; invalid → NM103 |
| `outputs` | array | No | Must be array if present; invalid → NM103 |
| `widgets_values` | any | No | Tolerated, not validated |
| `widgets_values_named` | any | No | Tolerated, not validated |
| `properties` | any | No | Tolerated, not validated |
| Unknown fields | any | No | Tolerated, not validated |

### Link structure

Root-graph links use the six-element array format: `[id, origin_id, origin_slot, target_id, target_slot, link_type]`. ComfyUI subgraph definitions may serialize each link as an object with the equivalent fields: `{ "id": ..., "origin_id": ..., "origin_slot": ..., "target_id": ..., "target_slot": ..., "type": ... }`. The engine normalizes both representations for validation; the object representation is accepted only inside a subgraph definition. Root-graph links remain arrays.

| Array index / object key | Field | Type | Required | Handling |
|---|---|---|---|---|
| 0 / `id` | `id` | string or int | Yes | Validated; invalid → NM301 |
| 1 / `origin_id` | `origin_id` | string or int | Yes | Must exist in nodes; missing → NM302 |
| 2 / `origin_slot` | `origin_slot` | int | Yes | Must be non-negative int; invalid → NM303 warning |
| 3 / `target_id` | `target_id` | string or int | Yes | Must exist in nodes; missing → NM302 |
| 4 / `target_slot` | `target_slot` | int | Yes | Must be non-negative int; invalid → NM303 warning |
| 5 / `type` | `link_type` | string or null | Yes (nullable) | Must be string or null; non-string → NM301 |

Malformed root-array entries are skipped by the parser and diagnosed by the engine. Subgraph object entries must contain all six named fields; malformed or incomplete objects are diagnosed by the engine.

### Node-side link references

Node input slots may contain a `link` field referencing a link ID. Node output slots may contain a `links` array referencing link IDs. The engine cross-checks these against the graph link collection:

- Mismatched references → NM305 warning
- Malformed link IDs → NM301 error
- Missing output link references → NM305 warning

### Subgraphs

| Structure | Handling |
|---|---|
| `definitions.subgraphs` array | Indexed by UUID `id` |
| Subgraph instance node (`type` is a UUID matching a definition) | Resolved and recursively validated |
| Missing definition (root graph) | NM401 error |
| Missing definition (nested subgraph) | NM403 error |
| Recursive subgraph reference | NM404 error |
| Malformed subgraph definition | NM402 error |
| GraphInput boundary node (-10) | Valid link endpoint in subgraph scope |
| GraphOutput boundary node (-20) | Valid link endpoint in subgraph scope |
| Unreferenced subgraph definitions | Still validated independently |

### Groups and visual metadata

| Field | Handling |
|---|---|
| `groups` array | Tolerated, not validated |
| Node `pos`/`size`/`flags`/`order`/`mode` | Tolerated, not validated |
| Root `config`, `extra`, `version`, `revision` | Tolerated, not validated |
| Root `id`, `last_node_id`, `last_link_id` | Tolerated, not validated |

## 4. Unknown-field handling

Unknown fields at any level (root, node, input slot, output slot, link) are tolerated. The parser reads only `nodes`, `links`, and `definitions`. Unknown fields are preserved in the source document but not interpreted. This accommodates ComfyUI schema evolution and frontend-added metadata.

## 5. Optional vs absent vs malformed

| Condition | Parser behavior | Engine behavior |
|---|---|---|
| Missing `links` key | Defaults to `[]` | No diagnostics |
| `links: null` | Defaults to `[]` | No diagnostics |
| `links: "not-a-list"` | Input error (exit 3) | N/A |
| Missing node `type` | Accepted (type=None) | NM202 warning |
| Node `inputs: "not-a-list"` | Accepted (stored as-is) | NM103 error |
| Link 6th field non-string | Accepted by parser | NM301 error |
| Non-dict node entry | Skipped by parser | NM101 error |
| Malformed link entry | Skipped by parser | NM301 error |

## 6. What is explicitly NOT supported

| Item | Reason |
|---|---|
| API prompt JSON | Different representation (execution-oriented vs editable graph). Rejected as input error in v0.2; analysis is deferred to the v0.3 backlog. See [M10-C feasibility decision](m10-api-json-feasibility.md). |
| Runtime execution | NodeMedic is a static analyzer; it does not launch ComfyUI or execute workflows. |
| Custom-node execution | Custom-node code is never imported or executed. |
| Model/asset verification | NodeMedic does not check for model file existence or availability. |
| Universal ComfyUI-version compatibility | Supported structures are documented; no claim is made about all ComfyUI versions. |

## 7. Regression fixtures (synthetic)

All fixtures below are **synthetic**, created for M10-B regression testing. They are not exported from any specific ComfyUI version and do not constitute independent verification of ComfyUI compatibility.

| Fixture | Category | Exit code | Expected diagnostics |
|---|---|---|---|
| `tests/fixtures/workflows/ui/minimal.json` | Minimal valid UI workflow | 0 | None |
| `tests/fixtures/workflows/ui/with_unknown_fields.json` | Extra unknown root and node fields | 0 | None |
| `tests/fixtures/workflows/ui/with_groups.json` | Groups and visual metadata | 0 | None |
| `tests/fixtures/workflows/ui/unknown_node_types.json` | Unknown custom node types | 0 | None |
| `tests/fixtures/workflows/ui/with_widget_variants.json` | Mixed widget value types | 0 | None |
| `tests/fixtures/workflows/ui/missing_optional_fields.json` | Optional fields absent | 0 | None |
| `tests/fixtures/workflows/ui/invalid_field_types.json` | Non-array inputs, non-string link type | 1 | NM103, NM301 |

All six M9 synthetic fixtures remain part of the regression corpus:
- `m9-01-clean-workflow.json` → exit 0, clean
- `m9-02-warning-link.json` → exit 0, NM305 warning
- `m9-03-missing-node.json` → exit 1, NM302 error
- `m9-05-nested-subgraph.json` → exit 0, clean
- `m9-06-large-workflow.json` → exit 0, clean
- `m9-07-clean-multi-link.json` → exit 0, clean

## 8. Limitations

- Format detection is heuristic-based (API prompt detection validates `class_type` as a non-empty string and `inputs` as a dict). It does not guarantee correct classification of all edge cases. API prompt analysis is not part of v0.2 and is deferred to the v0.3 backlog.
- No format version is extracted from the `version` field (tolerated but not interpreted).
- Widget values are tolerated but not validated against node type expectations.
- Slot bounds are only checked when the saved workflow contains the corresponding node slot metadata.
- **Coverage basis:** Deterministic regression coverage includes seven synthetic fixtures. Nine mixed-origin supplementary workflow samples were also checked locally; the corpus is supplementary exploratory evidence only because exact source/export provenance, redistribution permissions and independent expected-result labels are not recorded. Do not claim broad schema support or an accuracy rate from this sample.
- **No version verification:** No ComfyUI version has been identified as supported. The parser tolerates unknown fields but does not verify version-specific behavior.

## 9. Related documents

- `docs/m10-plan.md` — M10 specification and work package definitions
- `docs/m10-findings-traceability.md` — v0.1 corrective audit findings
- `docs/m10-json-contract.md` — JSON report and diagnostic compatibility (M10-E)
- `docs/diagnostics.md` — NM101–NM404 diagnostic reference
- `docs/architecture.md` — Component and data-flow overview
