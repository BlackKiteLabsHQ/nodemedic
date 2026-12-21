# M10-A — Corrective v0.1 Audit: Findings Traceability

**Milestone:** M10 — v0.2 corrective, compatibility and offline distribution
**Work package:** M10-A (P0) — v0.1 findings and corrective audit
**Branch:** feature/m10-v0.2-planning
**Commit baseline:** d969055 (Phase 0 baseline recorded)
**Status:** In progress

## Method

Each finding from v0.1 (documentation, known limitations, code inspection, M7/M8/M9 findings) is reviewed, reproduced where applicable, classified, and either corrected with a regression test or explicitly deferred with rationale.

No `src/nodemedic/` changes are made unless a confirmed defect requires one. Corrections are limited to fixtures, tests, docs, and provenance metadata where within M10 scope.

## Findings register

| # | Finding | Evidence | Severity | Reproduced | Classification | Correction | Regression test | Status |
|---|---|---|---|---|---|---|---|---|
| F-001 | NM501 (missing/incomplete workflow metadata) not implemented | docs/diagnostics.md line 49-50; README.md line 130-131; PLAN.md deferred features table | Low | N/A | Deferred feature | Defer to post-v0.2; document in M10 known limitations | N/A | Deferred |
| F-002 | API prompt JSON not supported | PLAN.md line 36 (v0.1 non-goal); docs/architecture.md line 93; docs/diagnostics.md line 42 | Medium | N/A | Known limitation (by design) | M10-C feasibility investigation completed; support deferred for v0.2 | docs/m10-api-json-feasibility.md | Deferred (documented) |
| F-003 | No standalone Windows/Linux binaries | docs/m10-plan.md section 3.5; PLAN.md deferred features | High | N/A | Missing feature (by design for v0.1) | M10-D packaging proof of concept and clean-system validation | N/A | In progress (M10-D) |
| F-004 | No explicit input size / node-count / link-count limits | docs/m10-plan.md section 5 (M10-F); parser.py has no byte-size guard | Medium | N/A | Known limitation | M10-F: measured limits with controlled failure behavior | N/A | Deferred to M10-F |
| F-005 | Python 3.12 not in CI matrix | docs/distribution-decision.md line 74-77 (tested locally, not CI-validated) | Low | N/A | CI gap | M10-H: consider adding 3.12 to matrix if justified | N/A | Deferred to M10-H |
| F-006 | macOS not tested | docs/distribution-decision.md line 77 | Low | N/A | Platform gap | Do not claim macOS support without testing | N/A | Deferred |
| F-007 | No performance thresholds approved | docs/m9-findings.md line 114-115 ("No predeclared performance threshold") | Low | N/A | Known limitation | M10-H: record representative performance data | N/A | Deferred to M10-H |
| F-008 | M9 independent reviewer pending | docs/m9-findings.md line 105; tests/expected-results-m9.json (independent_reviewer: pending) | Medium | N/A | Process gap | Outside M10 code scope; track for M9 closure | N/A | Deferred (M9 governance) |
| F-009 | Parser silently skips non-dict node entries | parser.py line 61-62 (`continue` for non-dict nodes); engine.py reports NM101 on raw source | Low | Yes (code inspection) | By design (parser tolerates, engine diagnoses) | No correction needed — existing behavior is intentional; covered by test_engine.py test_non_object_node_entry_is_reported | test_engine.py test_non_object_node_entry_is_reported | No defect |
| F-010 | Parser silently skips malformed links | parser.py line 78-79 (`continue` for non-6-element links); engine.py reports NM301 on raw source | Low | Yes (code inspection) | By design (parser tolerates, engine diagnoses) | No correction needed — existing behavior is intentional; covered by test_engine.py test_malformed_link_is_reported | test_engine.py test_malformed_link_is_reported | No defect |
| F-011 | No SBOM or licence review for bundled dependencies | docs/m10-plan.md section 3.5 (M10-D requires SBOM and licence review for v0.2 binaries) | High | N/A | Missing feature (by design for v0.1) | M10-D: SBOM and licence review before any binary build | N/A | Deferred to M10-D |
| F-012 | No format detection for input files | docs/m10-plan.md section 3.1 ("Detect and report the input format explicitly where possible") | Medium | N/A | Enhancement | M10-B: define format detection behavior | N/A | Deferred to M10-B |
| F-013 | v0.1.0 tag and release have zero build artifacts | docs/distribution-decision.md line 52 ("The Release has zero build artifacts — it is a source/tag release only") | Low | N/A | By design (v0.1.0 source-only release) | M10-D may attach binaries to v0.2 release with separate approval | N/A | Deferred to M10-D |

## Classification summary

| Classification | Count |
|---|---|
| Confirmed defect | 0 |
| Documentation defect | 0 |
| Test coverage gap | 0 |
| Known limitation | 7 (F-001, F-002, F-003, F-004, F-005, F-006, F-007) |
| Unverified report | 0 |
| Deferred feature | 2 (F-001, F-003) |
| By design / no defect | 3 (F-009, F-010, F-013) |
| Process gap | 1 (F-008) |
| Enhancement | 1 (F-012) |

## Corrections applied

No corrections applied in this phase. All findings are either:
- Known limitations deferred to specific M10 work packages (M10-B, M10-C, M10-D, M10-F, M10-H)
- By design (parser toleration pattern, v0.1.0 source-only release)
- Process/governance items outside M10 code scope (M9 independent review)

## Regression tests

No new regression tests added in this phase. Existing test coverage:
- test_engine.py: 44 tests covering all diagnostic codes, edge cases, malformed inputs
- test_parser.py: 13 tests covering parser acceptance gate and format detection
- test_cli.py: 48 tests covering CLI behavior, exit codes, scan isolation, format consistency, and JSON compatibility
- test_reporters.py: 27 tests covering terminal and JSON report contracts
- test_m9_corpus.py: 10 tests covering M9 regression corpus

All 142 tests run, 141 pass, 1 skipped (hard links unsupported on Android/Termux).

## Exit criteria check

| Criterion | Status |
|---|---|
| Every accepted finding is fixed, tested, or explicitly deferred | Complete — all 13 findings classified |
| Each correction has a regression test | N/A — no corrections required; existing tests cover by-design behaviors |
| Existing tests remain passing | Complete — 141 pass, 1 skipped (142 run) |
| Traceability documentation is current | Complete — this document |

## Next step

Phase 3 (M10-C — API prompt JSON feasibility) is complete: support deferred for v0.2 with a documented feasibility decision in docs/m10-api-json-feasibility.md. Proceed to Phase 4 (M10-E — JSON report and diagnostic stability, already documented in docs/m10-json-contract.md) or Phase 5 (M10-F — Security, privacy and parser resilience).
