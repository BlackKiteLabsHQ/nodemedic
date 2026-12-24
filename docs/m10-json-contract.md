# NodeMedic M10-E — JSON Report and Diagnostic Compatibility

**Milestone:** M10 — v0.2 corrective, compatibility and offline distribution
**Work package:** M10-E (P0) — JSON report and diagnostic compatibility
**Branch:** feature/m10-v0.2-planning
**Status:** The batch report contract includes explicit scan-level errors and `completed` / `truncated` / `failed` batch states. Verification for the current remediation commits is tracked by the exact-head GitHub Actions runs; no acceptance claim is made here.

## 1. Compatibility policy

NodeMedic v0.2 preserves the v0.1 JSON report contract. The following rules are mandatory:

| Rule | Description |
|---|---|
| No repurposed diagnostic identifiers | Existing NM-codes keep their existing meanings |
| No changed field semantics | Existing JSON fields retain their v0.1 types and meanings |
| Additive fields only | New fields (e.g. `format`) are added; none are removed or repurposed |
| Preserve exit codes | Exit codes 0/1/2/3 retain their v0.1 meanings |
| Preserve status semantics | `analysis_status`, `workflow_status` meanings unchanged |
| Schema version explicit | `schema_version` remains "1.0"; not incremented for additive changes |
| Breaking changes require approval | Any breaking change needs documented reason + migration path, owner-approved |

## 2. v0.1 JSON report schema (preserved in v0.2)

### Single-file report

| Field | Type | Nullable | Meaning |
|---|---|---|---|
| `schema_version` | string | No | Report schema version ("1.0") |
| `format` | string | No | Additive in v0.2: `saved_ui_workflow`, `api_prompt`, or `unknown` |
| `analysis_status` | string | No | `"completed"` or `"failed"` |
| `workflow_status` | string | No | `"clean"`, `"issues_found"`, or `"not_analyzed"` |
| `analysis_error` | object \| null | Yes | Present when `analysis_status` is `"failed"` |
| `diagnostics` | array | No | Array of diagnostic objects (empty when none) |
| `summary` | object | No | `{total, errors, warnings, info}` |

### Diagnostic object

| Field | Type | Nullable | Meaning |
|---|---|---|---|
| `code` | string | No | Diagnostic identifier (NM101–NM404) |
| `severity` | string | No | `"error"`, `"warning"`, or `"info"` |
| `title` | string | No | Human-readable diagnostic title |
| `message` | string | No | Human-readable diagnostic message |
| `file` | string | No | Path to the analyzed workflow file |
| `json_path` | string \| null | Yes | JSON pointer to the offending element |
| `node_id` | string \| int \| null | Yes | Node involved, if any |
| `link_id` | string \| int \| null | Yes | Link involved, if any |
| `remediation` | string \| null | Yes | Suggested remediation, if any |
| `details` | object | No | Additional structured detail (default `{}`) |

### Batch report

| Field | Type | Nullable | Meaning |
|---|---|---|---|
| `schema_version` | string | No | Report schema version ("1.0") |
| `batch_status` | string | No | `"completed"`, `"truncated"`, or `"failed"` |
| `scan_errors` | array | No | Scan-level enumeration, permission, directory, resource-limit, or output-path errors; these are not file results |
| `files` | array | No | Per-file results only; scan-level errors are excluded |
| `summary` | object | No | `{total_files, clean_files, error_files, total_diagnostics, errors, warnings, info}` |

### Per-file batch entry

| Field | Type | Nullable | Meaning |
|---|---|---|---|
| `file` | string | No | Path to the analyzed workflow file |
| `exit_code` | int | No | 0 clean, 1 workflow errors, 3 input error |
| `format` | string | No | Additive in v0.2: `saved_ui_workflow`, `api_prompt`, or `unknown` |
| `diagnostics` | array | No | Array of diagnostic objects (empty when none) |
| `analysis_error` | object \| null | Yes | Present when exit_code is 3 |

## 3. Exit-code behavior (preserved)

| Code | Meaning |
|---|---|
| 0 | Analysis completed without workflow errors (warnings permitted) |
| 1 | Analysis completed, one or more workflow errors found |
| 2 | Invalid CLI arguments / usage error |
| 3 | Input/read/parse failure, safe-depth failure, directory failure, report-write failure |

For batch scans, per-file input/safe-depth failures take precedence over workflow errors. Directory enumeration and permission failures are recorded in the top-level `scan_errors` array and set `batch_status` to `failed`. Resource-limit exhaustion records a scan error and sets `batch_status` to `truncated`. A completed scan with no scan-level failure uses `batch_status: "completed"`. Scan-level errors do not inflate `summary.total_files`, `clean_files`, or `error_files`. If enumeration is incomplete and `--output` names an existing path, the scanner also refuses report output because it cannot prove that the existing path is not an undiscovered input (including a hard-link alias). The refusal is reported as an `output_path_error`; the existing file is preserved.

## 4. Additive format classification

No intentional deviations exist between v0.1 and v0.2 JSON output. The `format` field is purely additive. All existing v0.1 fields, types, values, and meanings are preserved.

| Area | v0.1 behavior | v0.2 behavior | Reason |
|---|---|---|---|
| Input format field | Not present | `format` field added with values `saved_ui_workflow`, `api_prompt`, or `unknown` | Additive only; no existing field changed |
| API prompt JSON | Rejected with "Not a supported ComfyUI UI workflow: expected a top-level 'nodes' array." (exit 3) | Rejected with same message (exit 3); format classified as `api_prompt` | v0.2 adds format classification before rejection; error message unchanged |

All other fields, types, and meanings are unchanged. The `format` field is purely additive.

## 5. Compatibility tests

The following tests verify v0.2 output against captured v0.1 golden fixtures. Path separators are normalized (\\\\ -> /) for cross-platform comparison; production path behavior is unchanged.

| Test | Covers |
|---|---|
| `test_clean_workflow_matches_v01` | Clean single-file workflow — exact match minus additive `format` |
| `test_warning_workflow_matches_v01` | Warning-only workflow — exact match minus additive `format` |
| `test_example_workflow_warning_matches_v01` | Workflow with errors — exact match minus additive `format` |
| `test_invalid_json_matches_v01_structure` | Invalid JSON — all v0.1 fields preserved, `format` = `unknown` |
| `test_unreadable_file_matches_v01_structure` | Unreadable file — all v0.1 fields preserved, `format` = `unknown` |
| `test_batch_scan_matches_v01_structure` | Batch scan — all v0.1 per-file fields preserved, `format` additive, actual batch summary validated independently |
| `test_format_field_is_additive_only` | No v0.1 field removed or changed; only `format` added |

No intentional deviations exist between v0.1 and v0.2 JSON output. The `format` field is purely additive. The API prompt error message is unchanged from v0.1.

Golden fixtures are stored in `tests/fixtures/expected-v01/`.

## 6. Golden fixtures

| Fixture | Source | v0.1 exit code |
|---|---|---|
| `clean_workflow.json` | `tests/fixtures/workflows/valid/known_working.json` | 0 |
| `warning_workflow.json` | `tests/fixtures/workflows/warnings/broken_connections.json` | 0 |
| `example_workflow_warning.json` | `tests/fixtures/workflows/realworld/example_workflow.json` | 0 |
| `invalid_json.json` | Invalid JSON document | 3 |
| `unreadable_file.json` | Nonexistent file path | 3 |
| `batch_scan.json` | Recursive scan of `tests/fixtures/workflows/` | 3 (batch-level) |

## 7. Verification

- Python 3.14.6: Historical baseline: 142 tests run, 141 pass, 1 skipped (superseded by the expanded regression suite after the external audit fixes).
- Python 3.10.15: Historical baseline: 142 tests run, 141 pass, 1 skipped (superseded by the expanded regression suite after the external audit fixes).
- Skip reason: `test_scan_output_protects_hardlink_alias` — `os.link` not available on Android/Termux

## 8. Related documents

- `docs/m10-plan.md` — M10 specification and work package definitions
- `docs/m10-format-compatibility.md` — ComfyUI UI workflow format compatibility (M10-B)
- `docs/diagnostics.md` — NM101–NM404 diagnostic reference
- `docs/architecture.md` — Component and data-flow overview


The post-audit regression suite contains 193 tests. Exact-head push and PR test matrices passed on Python 3.10, 3.12 and 3.14 across Ubuntu and Windows.

## 9. Batch scan aggregate semantics

The batch summary is intentionally not a count of warning-free workflows. A file with warning-only diagnostics has exit code 0 and contributes to clean_files, while its per-file workflow_status may still be issues_found. `batch_status` describes the directory-scan operation, not the validity of individual workflows. `completed` means enumeration and report assembly completed; `truncated` means a configured scan resource limit stopped enumeration or analysis; `failed` means directory enumeration, permission, or directory access failed. Scan-level failures are represented in `scan_errors`, not as synthetic entries in `files`, and do not contribute to per-file totals. Consumers must inspect each file's workflow_status and analysis_error, plus the top-level exit code. Input, read, directory and scan-limit failures produce exit code 3 and take precedence over workflow-error exit code 1.
