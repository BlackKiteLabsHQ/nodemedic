# M10-A — Corrective v0.1 Audit: Findings Traceability

**Milestone:** M10 — v0.2 corrective, compatibility and offline distribution  
**Work package:** M10-A (P0) — v0.1 findings and corrective audit  
**Branch:** feature/m10-v0.2-planning  
**Audit reconciliation:** 2026-12-22  
**Status:** Partial — register reconciled to observed implementation; final source-of-truth review and disposition approval remain open.

## Method

Findings from v0.1 documentation, known limitations, code inspection, M7/M8/M9 reviews and accepted owner decisions are classified as corrected, no defect/by design, deferred, or still open. A finding is not complete merely because a work package is named as its owner: a correction needs implementation evidence and regression coverage, while a deferral needs an explicit rationale and known-limitation treatment.

This register is not a substitute for the complete M10 acceptance matrix in [docs/m10-acceptance-audit.md](m10-acceptance-audit.md).

## Findings register

| # | Finding | Evidence / current observation | Classification | Disposition | Status |
|---|---|---|---|---|---|
| F-001 | NM501 (missing/incomplete workflow metadata) is not implemented | Existing diagnostic catalogue and README continue to identify NM501 as unimplemented | Deferred feature | Defer to the v0.3 backlog; retain as an explicit v0.2 limitation | Deferred to v0.3 backlog |
| F-002 | API prompt JSON is not analyzed | M10-C feasibility record documents the separate data model and validation requirements; parser heuristically classifies credible API-shaped JSON and rejects it | Known limitation / future feature | Defer API prompt analysis to the v0.3 backlog; preserve safe rejection and do not claim support in v0.2 | Complete — deferred to v0.3 backlog |
| F-003 | No standalone Windows/Linux binaries | No standalone binary packaging implementation or binary acceptance evidence in the audited branch | Missing v0.2 deliverable | Complete M10-D, including clean/offline tests and distribution evidence | Open — P0 |
| F-004 | Parser resource limits are incomplete | Parser defines a 10 MiB maximum and checks stat().st_size before read_text(); JSON/analyzer recursion failures are caught. No strict bounded read, node/link caps, explicit subgraph-depth or time/resource ceilings were found | Security/resilience gap | Complete M10-F with measured limits, bounded reads and adversarial regression tests | Partial — P0 |
| F-005 | Python 3.12 is absent from the CI matrix | Current test and packaging matrices list Python 3.10 and 3.14; Python 3.12 was previously tested locally | CI coverage gap | Keep support claims limited to verified matrix or add 3.12 with owner-approved scope | Open — M10-H |
| F-006 | macOS is not tested | Current approved v0.2 scope excludes macOS binaries | Platform limitation | Defer macOS binaries to the v0.3 backlog; do not claim macOS support in v0.2 | Deferred to v0.3 backlog |
| F-007 | No approved performance thresholds or reproducible benchmark report | M9 notes host-dependent timing observations; no M10 threshold or benchmark acceptance report found | Performance evidence gap | Define representative small/median/large cases and record time/memory/file/graph sizes | Open — M10-H |
| F-008 | M9 independent human reviewer is pending | M9 expected results are maintainer-authored; no independent human reviewer is recorded | Governance/evidence gap | Obtain reviewer independent of parser/rule authors and expected-result authors; disposition findings | Open — M10-G |
| F-009 | Parser skips non-dict node entries during normalization | Engine validates raw source and reports NM101; regression test exists | By design / no defect identified | Preserve parser/engine boundary; no code correction required | No defect |
| F-010 | Parser skips malformed link entries during normalization | Engine validates raw source and reports NM301; regression test exists | By design / no defect identified | Preserve parser/engine boundary; no code correction required | No defect |
| F-011 | No SBOM or licence review for bundled dependencies | No standalone binaries or bundled runtime dependency set exists yet | Missing v0.2 distribution evidence | Complete per-component redistribution review, notices and SBOM as part of M10-D | Open — P0 |
| F-012 | No input format detection | Parser implements _detect_format() and _looks_like_api_prompt(); public-path and CLI tests assert saved_ui_workflow, api_prompt and unknown cases | Implemented enhancement | Retain heuristic limitations in documentation; do not imply exhaustive detection | Implemented — verification in M10-B/E |
| F-013 | v0.1.0 release has no attached build artifacts | v0.1.0 was intentionally a source/tag release under the approved GitHub-only distribution decision | By design for v0.1 | No retroactive v0.1 change; v0.2 assets remain separately approval-gated | No defect |

## Classification summary

| Classification | Count |
|---|---:|
| Deferred feature / limitation | 2 (F-001, F-002) |
| Open P0 deliverable or gate | 3 (F-003, F-004, F-011) |
| Open P1 evidence/CI item | 3 (F-005, F-007, F-008) |
| Deferred by approved platform scope | 1 (F-006) |
| By design / no defect | 2 (F-009, F-010) |
| Implemented enhancement | 1 (F-012) |
| By design for v0.1 | 1 (F-013) |
| **Total** | **13** |

## Regression and verification evidence

M10-specific regression coverage is distributed across:

- tests/test_parser.py — format detection, parser acceptance and input-size behavior.
- tests/test_cli.py — format reporting, API rejection, v0.1 golden-report comparisons and batch compatibility.
- tests/test_engine.py — malformed node/link structure and diagnostic behavior.
- tests/fixtures/expected-v01/ — captured v0.1 JSON report expectations.

The previously inspected cross-platform run for commit 2f2978c2d2f46de838bdcd829795784835f59a0d5328f8b28f1c54929ccb73fb passed four Ubuntu/Windows × Python 3.10/3.14 jobs. The associated local report was 145 passed, 1 skipped. This is historical evidence for that commit, not a fresh verification of the exact current branch tip. Do not copy this count into a current status statement without a new run tied to the candidate SHA.

## M10-A exit criteria check

| Criterion | Status |
|---|---|
| Every accepted finding has a disposition | Partial — 13 entries classified; source issue/PR evidence reconciliation remains to be confirmed |
| Confirmed corrections have regression coverage | Partial — existing tests cover identified parser/engine behavior; no claim that all accepted v0.1 findings were reproduced |
| Deferred items have owner-facing rationale | Complete for F-001, F-002 and F-006 as v0.3 backlog deferrals, and F-013 as a v0.1 release decision |
| Test evidence is tied to the exact current candidate | Open — historical run exists; current branch-tip SHA/run pairing not established in this audit |
| Traceability documentation reflects current code | Updated 2026-12-22; requires final review after remaining M10-F/D work |

## Next step

Complete the remaining accepted-finding reconciliation and keep M10-A open until each accepted item is linked to its source evidence and final disposition. M10-F and M10-D remain P0 release blockers.