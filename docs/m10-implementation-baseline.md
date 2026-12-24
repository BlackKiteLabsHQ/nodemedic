# M10 Implementation Baseline

> **Historical snapshot:** This document records the Phase 0 baseline before M10 application-code changes. It is not a description of the current branch state. For current implementation and acceptance status, use [docs/m10-acceptance-audit.md](m10-acceptance-audit.md). The source-unchanged and no-size-limit statements below describe that historical baseline only.

**Milestone:** M10 — v0.2 corrective, compatibility and offline distribution
**Branch:** feature/m10-v0.2-planning
**Phase:** Phase 0 — Establish implementation baseline
**Status:** Complete — baseline recorded before any application code changes

## 1. Repository and branch

| Item | Value |
|---|---|
| Repository | BlackKiteLabsHQ/nodemedic |
| Branch | feature/m10-v0.2-planning |
| Commit | a5193a188decae35929f466de210ba0d7f992e543f892bcb560c19f28af35881 |
| Upstream | origin/feature/m10-v0.2-planning (tracked, up to date) |
| Main HEAD (M9 merge) | d240541e9078591d53fa9cf6a087ba3e75c1b7080f0ed78d28f59261e9832615 |
| M9 PR | #9 — squash-merged into main |
| M9 branch | feature/m9-representative-workflow-validation |
| Working tree | Clean (only .hermes/ runtime metadata untracked) |
| Application source changed | No — src/nodemedic/ is untouched |

## 2. Environment

| Item | Value |
|---|---|
| Python version (primary) | 3.14.6 |
| Python version (secondary, tested) | 3.10.15 |
| Operating system | Android 15 / aarch64-v8a / Termux |
| Architecture | arm64-v8a |
| RAM | ~11 GiB |
| venv support | Not available (ensurepip broken on this platform) |
| pip | Available as `pip` / `python3.14 -m pip` |
| Test invocation | `PYTHONPATH=src python3 -m unittest discover -s tests` |
| os.link availability | No — hard-link tests skipTest |
| /tmp writability | Restricted; use scratch dir for temp files |

## 3. Package dependencies

| Item | Value |
|---|---|
| Runtime dependencies | None (`dependencies = []` in pyproject.toml) |
| Build dependencies | setuptools==80.9.0, build==1.2.2, wheel==0.45.1, twine==6.1.0, pip==26.3.1 |
| Packaging | pyproject.toml (setuptools build backend) |
| Console script | `nodemedic = "nodemedic.cli:main"` |
| Module invocation | `python -m nodemedic` |
| Package layout | src/ layout (`package-dir = {"": "src"}`) |
| PyPI status | Deferred; GitHub-only distribution |

## 4. Source architecture

**Layered architecture** (per docs/architecture.md):

| Layer | File | Responsibility |
|---|---|---|
| CLI | src/nodemedic/cli.py | argparse `check`/`scan` commands, --format/--output/--recursive, exit codes 0/1/2/3 |
| Parser | src/nodemedic/parser.py | JSON loading, UI-workflow shape validation, WorkflowInputError (exit 3) |
| Models | src/nodemedic/models.py | Diagnostic, WorkflowNode, WorkflowLink, ParsedWorkflow, ScanResult dataclasses |
| Diagnostic engine | src/nodemedic/engine.py | Structural validation rules, NM101–NM404 diagnostics, recursive subgraph traversal |
| Diagnostic helpers | src/nodemedic/diagnostics.py | `error()` / `warning()` constructors |
| Directory scanner | src/nodemedic/scanner.py | Per-file batch analysis, fault isolation, sorted results |
| Terminal reporter | src/nodemedic/reporters/terminal.py | Human-readable single-file and batch output |
| JSON reporter | src/nodemedic/reporters/json_report.py | Schema version 1.0 JSON single-file and batch output |

**Data flow:** CLI → Parser (load_workflow) → ParsedWorkflow → Engine (analyze_workflow) → Diagnostic list → Reporter → stdout / --output file

**Parser/engine boundary:** Parser is the hard acceptance gate (exit 3). Engine is the diagnostic layer (exit 1). Parser rejects non-dict roots, missing/non-list `nodes`, non-list `links`, API-prompt-shaped input. Engine re-validates structure defensively on raw source.

**Key implementation details:**
- Package version: 0.1.0 (src/nodemedic/__init__.py)
- No third-party runtime dependencies
- Python standard library only (json, argparse, pathlib, uuid, dataclasses, enum)
- Subgraphs: recursive support via definitions.subgraphs, GraphInput (-10) / GraphOutput (-20) boundary pseudo-nodes
- Link format: 6-element arrays `[id, origin_id, origin_slot, target_id, target_slot, link_type]`
- Diagnostic severity: ERROR, WARNING, INFO (no INFO diagnostics currently emitted)

## 5. Test architecture

| Item | Value |
|---|---|
| Test framework | Python unittest (standard library) |
| Test discovery | `python -m unittest discover -s tests` |
| Test files | 5: test_cli.py, test_engine.py, test_m9_corpus.py, test_parser.py, test_reporters.py |
| Fixture path | tests/fixtures/ (m9 corpus + workflows subdirectories) |
| M9 corpus path | tests/fixtures/m9/ (6 synthetic fixtures + MANIFEST.md + INCLUSION.md) |
| External validation metadata | tests/m9-external-validation.json |
| Expected results | tests/expected-results-m9.json |
| CI test command | `python -m unittest discover -s tests -v` |
| CI matrix | ubuntu-latest × windows-latest, Python 3.10 × 3.14 |
| CI trigger | push to main/feature/**, pull_request, workflow_dispatch |
| CI checkout | Pinned to event SHA via actions/checkout v7 |

## 6. Supported input formats

| Format | Status |
|---|---|
| Saved ComfyUI UI workflow JSON | Supported (primary format) |
| API prompt JSON | Not supported — rejected as input error (exit 3), tested as negative input at tests/fixtures/workflows/unsupported/api_format.json |
| Non-JSON files | Rejected (invalid JSON input error) |
| Non-dict root | Rejected (input error) |
| Missing/non-list nodes | Rejected (input error) |
| Non-list links | Rejected (input error) |

## 7. Existing diagnostic catalogue

| Code | Meaning | Severity |
|---|---|---|
| NM101 | Invalid graph node collection or node entry | Error |
| NM103 | Invalid node slot metadata or output link references | Error |
| NM201 | Duplicate node ID | Error |
| NM202 | Missing or invalid node type | Warning |
| NM203 | Missing or invalid node ID | Error |
| NM301 | Malformed workflow link / invalid link endpoint | Error |
| NM302 | Link references a missing node | Error |
| NM303 | Invalid or out-of-range connection slot | Warning |
| NM304 | Duplicate link ID | Error |
| NM305 | Node input/output link references disagree | Warning |
| NM401 | Missing subgraph definition (root graph) | Error |
| NM402 | Malformed subgraph definition | Error |
| NM403 | Nested subgraph references missing definition | Error |
| NM404 | Recursive subgraph reference loop | Error |

**Not implemented as diagnostics:** NM001 (invalid JSON → input error, exit 3), NM501 (metadata completeness → deferred).

## 8. JSON report structure

**Schema version:** 1.0

**Single-file report top-level fields:**
- `schema_version` (string)
- `analysis_status` ("completed" | "failed")
- `workflow_status` ("clean" | "issues_found" | "not_analyzed")
- `analysis_error` (object | null)
- `diagnostics` (array of diagnostic objects)
- `summary` (object: total, errors, warnings, info)

**Diagnostic object fields:** code, severity, title, message, file, json_path, node_id, link_id, remediation, details

**Batch report top-level fields:** schema_version, batch_status, files (array), summary (total_files, clean_files, error_files, total_diagnostics, errors, warnings, info)

**Per-file batch fields:** file, exit_code, diagnostics (array), analysis_error (object | null)

## 9. CLI behavior and exit codes

| Command | Description |
|---|---|
| `nodemedic check <workflow.json>` | Analyze one workflow file |
| `nodemedic scan <directory>` | Analyze all .json files in a directory |
| `nodemedic --version` | Display version |

| Option | Values | Default |
|---|---|---|
| --format | terminal, json | terminal |
| --output | path to report file | stdout |
| --recursive | flag (scan only) | false |

| Exit code | Meaning |
|---|---|
| 0 | Analysis completed without workflow errors (warnings permitted) |
| 1 | Analysis completed, one or more workflow errors found |
| 2 | Invalid CLI arguments / usage error |
| 3 | Input/read/parse failure, safe-depth failure, directory failure, report-write failure |

**Safety:** Report output path cannot alias an input workflow file (direct path, symlink, hard link). Source workflow files are never modified. Warnings do not cause exit code 1. For batch scans, input/safe-depth failures take precedence over workflow errors.

## 10. CI matrix at Phase 0 baseline capture (historical)

| Job | OS | Python | Trigger |
|---|---|---|---|
| Tests | ubuntu-latest, windows-latest | 3.10, 3.14 | push (main, feature/**), PR |
| Packaging | ubuntu-latest, windows-latest | 3.10, 3.14 | push (M8 branch only), PR |

**Tests workflow:** checkout at event SHA → setup Python → `pip install --no-deps .` → `python -m unittest discover -s tests -v` → `nodemedic --version`

**Packaging workflow:** install build tooling from requirements-build.txt → `python -m build --outdir dist .` → record BUILD-INFO.txt → record SHA256SUMS.txt → `twine check` → inspect artifacts → install wheel/sdist in clean venv → smoke test `nodemedic --version` and check known_working.json

## 11. Packaging method

| Item | Value |
|---|---|
| Build tool | python -m build (isolated) |
| Artifacts | wheel (.whl) + sdist (.tar.gz) |
| Distribution channel | GitHub Releases (approved), PyPI deferred |
| Build provenance | dist/BUILD-INFO.txt (source commit, workflow, runner OS, Python/pip versions, pip freeze) |
| Artifact hashes | dist/SHA256SUMS.txt (generated by scripts/record_hashes.py) |
| Twine check | Validates wheel and sdist metadata |
| Clean-install smoke test | venv install → CLI version → check known workflow |

## 12. Baseline test results

**Command:** `PYTHONPATH=src python3 -m unittest discover -s tests -v`

| Python version | Tests run | Passed | Failed | Skipped | Result |
|---|---|---|---|---|---|
| 3.14.6 | 142 | 141 | 0 | 1 | OK |
| 3.10.15 | 142 | 141 | 0 | 1 | OK |

**Skip reason:** `test_scan_output_protects_hardlink_alias` — `os.link` not available on Android/Termux

**Test breakdown by file:**
- test_cli.py: 48 tests (all pass)
- test_engine.py: 44 tests (all pass)
- test_m9_corpus.py: 10 tests (all pass)
- test_parser.py: 13 tests (all pass)
- test_reporters.py: 27 tests (all pass)

## 13. Known implementation limitations at Phase 0 baseline capture (historical)

| Limitation | Details |
|---|---|
| No standalone binaries | Source-only distribution via pip/GitHub; M10-D addresses this |
| No API prompt JSON support | Rejected as non-UI-workflow input error; M10-C conditional investigation |
| Parser resource limits | At the Phase 0 baseline, the parser used a pre-read `stat()` size check and controlled JSON/analyzer `RecursionError` handling. The check-then-`read_text()` pattern was not a strict bounded read; node-count, link-count, explicit subgraph-depth and time/resource limits were not yet implemented (subsequently addressed in M10-F) |
| No independent review | M9 baselines are maintainer-authored; independent_reviewer=pending (M9, M10-G) |
| No real-world fixtures in corpus | External externally sourced workflow samples are supplementary evidence only, not committed (M9) |
| No local inventory | Environment/custom-node discovery is not implemented (deferred per PLAN.md) |
| No telemetry/network | Analysis path is offline and read-only by design |
| No HTML reports | Terminal and JSON only |
| No custom-node execution | Static analysis only; custom-node code never imported or executed |
| No model download/verification | Runtime assets not checked |
| macOS binaries | Not in scope for v0.2 (M10-D explicitly excludes unless separately justified) |
| Performance thresholds | No predeclared thresholds; M9 timing observations are host-dependent only |
| Python 3.12 CI | Not included in the Phase 0 baseline CI matrix (3.10 and 3.14 only); subsequently added to the M10 matrix |

## 14. Historical application-source baseline

At the time this Phase 0 snapshot was recorded, `src/nodemedic/` had zero modifications from M8/M9. Subsequent M10 commits changed `src/nodemedic/parser.py`, `cli.py`, `models.py`, `scanner.py`, and `reporters/json_report.py`; the statement below is historical, not current. All M8/M9 changes were limited to:
- Documentation (README, roadmap, m9-findings, distribution-decision)
- Packaging files (pyproject.toml, MANIFEST.in, requirements-build.txt, packaging.yml)
- Test fixtures and expected results (tests/fixtures/m9/, tests/expected-results-m9.json)
- Test files (tests/test_m9_corpus.py)
- CI workflows (.github/workflows/tests.yml pinned to commit SHA)
- Scripts (scripts/record_hashes.py)

## 15. Phase 0 exit criteria

- [x] Historical baseline: 141 pass, 1 skipped (142 run); superseded by the expanded regression suite and exact-head CI for the final candidate.
- [x] Current implementation architecture understood (layered CLI→Parser→Models→Engine→Reporters)
- [x] No application code changed (src/nodemedic/ untouched)
- [x] Baseline documentation committed and pushed (this file)

## 16. Historical next step

The original Phase 0 next step was M10-A. Implementation has since progressed beyond that baseline. Current work-package and release-acceptance status is maintained in [docs/m10-acceptance-audit.md](m10-acceptance-audit.md).


Post-audit regression update (2026-12-24): 193 tests passed in exact-head push and PR CI across Python 3.10, 3.12 and 3.14 on Ubuntu and Windows; documentation checks, compileall, synthetic benchmarks, packaging and both standalone targets passed.
