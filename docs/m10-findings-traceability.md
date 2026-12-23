# M10-A — Corrective v0.1 Audit: Findings Traceability

**Milestone:** M10 — v0.2 corrective, compatibility and offline distribution  
**Work package:** M10-A (P0) — v0.1 findings and corrective audit  
**Branch:** feature/m10-v0.2-planning  
**Audit reconciliation:** 2026-12-23  
**Status:** Implementation traceability updated 2026-12-23; final source issue/PR reconciliation and owner disposition approval remain open.

## Method

Findings from v0.1 documentation, known limitations, code inspection, M7/M8/M9 reviews and accepted owner decisions are classified as corrected, no defect/by design, deferred, or still open. A finding is not complete merely because a work package is named as its owner: a correction needs implementation evidence and regression coverage, while a deferral needs an explicit rationale and known-limitation treatment.

This register is not a substitute for the complete M10 acceptance matrix in [docs/m10-acceptance-audit.md](m10-acceptance-audit.md).

## Findings register

| # | Finding | Evidence / current observation | Classification | Disposition | Status |
|---|---|---|---|---|---|
| F-001 | NM501 (missing/incomplete workflow metadata) is not implemented | Existing diagnostic catalogue and README continue to identify NM501 as unimplemented | Deferred feature | Defer to the v0.3 backlog; retain as an explicit v0.2 limitation | Deferred to v0.3 backlog |
| F-002 | API prompt JSON is not analyzed | M10-C feasibility record documents the separate data model and validation requirements; parser heuristically classifies credible API-shaped JSON and rejects it | Known limitation / future feature | Defer API prompt analysis to the v0.3 backlog; preserve safe rejection and do not claim support in v0.2 | Complete — deferred to v0.3 backlog |
| F-003 | No standalone Windows/Linux binaries | PyInstaller build workflow and bundle assembly scripts now target Windows x86-64 and Ubuntu 22.04/Linux x86-64; exact-head CI rerun is pending | Missing v0.2 deliverable | Pass both standalone build/smoke-test jobs and inspect generated artifacts | Implemented — CI verification pending |
| F-004 | Parser resource limits are incomplete | Bounded 10 MiB read; 128 JSON depth; 100k node, 200k link, 10k subgraph-definition and 32 subgraph-depth caps; cooperative 15-second analyzer deadline; incremental scandir batch traversal with entry/file/directory/depth/time ceilings; deterministic stack/enumeration regression tests | Security/resilience gap | Verify exact-head cross-platform CI and complete independent security review | Implemented — exact-head CI/review pending |
| F-005 | Python 3.12 is absent from the CI matrix | Test and packaging matrices now include Python 3.10, 3.12 and 3.14 | CI coverage gap | Verify all three Python versions on the exact PR head | Implemented — CI verification pending |
| F-006 | macOS is not tested | Current approved v0.2 scope excludes macOS binaries | Platform limitation | Defer macOS binaries to the v0.3 backlog; do not claim macOS support in v0.2 | Deferred to v0.3 backlog |
| F-007 | No approved performance thresholds or reproducible benchmark report | `scripts/benchmark_workflows.py` defines 100/5,000/20,000-node synthetic cases and large-case budgets of 15 seconds and 128 MiB Python-traced peak | Performance evidence gap | Run on exact-head CI and retain benchmark artifacts; obtain real-export timings where permitted | Implemented — benchmark execution pending |
| F-008 | M9 independent human reviewer is pending | M9 expected results are maintainer-authored; no independent human reviewer is recorded | Governance/evidence gap | Obtain reviewer independent of parser/rule authors and expected-result authors; disposition findings | Open — M10-G |
| F-009 | Parser skips non-dict node entries during normalization | Engine validates raw source and reports NM101; regression test exists | By design / no defect identified | Preserve parser/engine boundary; no code correction required | No defect |
| F-010 | Parser skips malformed link entries during normalization | Engine validates raw source and reports NM301; regression test exists | By design / no defect identified | Preserve parser/engine boundary; no code correction required | No defect |
| F-011 | No SBOM or licence review for bundled dependencies | PyInstaller/CPython licensing decision documented; build script copies Python and PyInstaller licence texts and emits CycloneDX SBOM/notices; standalone workflow validates generated SBOMs against the official CycloneDX 1.6 JSON schema | Missing v0.2 distribution evidence | Verify schema validation and licence files in both successful platform artifacts; complete final owner/licence review | Implemented — exact-head artifact verification pending |
| F-012 | No input format detection | Parser implements _detect_format() and _looks_like_api_prompt(); public-path and CLI tests assert saved_ui_workflow, api_prompt and unknown cases | Implemented enhancement | Retain heuristic limitations in documentation; do not imply exhaustive detection | Implemented — verification in M10-B/E |
| F-013 | v0.1.0 release has no attached build artifacts | v0.1.0 was intentionally a source/tag release under the approved GitHub-only distribution decision | By design for v0.1 | No retroactive v0.1 change; v0.2 assets remain separately approval-gated | No defect |

## Classification summary

| Classification | Count |
|---|---:|
| Deferred feature / limitation | 2 (F-001, F-002) |
| Open P0 implementation gaps | 0 (F-003, F-004, F-011 implementation added; CI/artifact verification pending) |
| Open P1 evidence/approval gate | 1 (F-008; F-005/F-007 implementation added, verification pending) |
| Deferred by approved platform scope | 1 (F-006) |
| By design / no defect | 2 (F-009, F-010) |
| Implemented enhancement | 1 (F-012) |
| By design for v0.1 | 1 (F-013) |
| **Total** | **13** |

## Source evidence mapping

The current register maps findings to the following repository records. The original M7-M9 review notes and accepted release decisions are documented in the corresponding merged milestone PRs; the register does not currently contain separate GitHub issue numbers for each finding.

| Finding | Source-of-truth evidence |
|---|---|
| F-001 — NM501 metadata completeness | [Diagnostic catalogue](diagnostics.md), [README limitations](../README.md), v0.3 deferred backlog |
| F-002 — API prompt JSON | [M10-C feasibility record](m10-api-json-feasibility.md), parser format-detection tests |
| F-003 — standalone binaries | Approved v0.2 scope in [M10 plan](m10-plan.md), [binary distribution record](m10-binary-distribution.md), standalone CI workflow |
| F-004 — parser resource limits | `src/nodemedic/parser.py`, `src/nodemedic/engine.py`, [security review](m10-security-review.md), parser/CLI regression tests |
| F-005 — Python 3.12 CI coverage | `.github/workflows/tests.yml` and `.github/workflows/packaging.yml` |
| F-006 — macOS support | Approved v0.2 non-goals in [M10 plan](m10-plan.md) and v0.3 backlog |
| F-007 — performance evidence | `scripts/benchmark_workflows.py` and benchmark step in the Tests workflow |
| F-008 — independent reviewer | M9 acceptance record and [PR #9](https://github.com/BlackKiteLabsHQ/nodemedic/pull/9); reviewer remains unassigned |
| F-009 — malformed node normalization | `src/nodemedic/parser.py`, `src/nodemedic/engine.py`, `tests/test_engine.py` |
| F-010 — malformed link normalization | `src/nodemedic/parser.py`, `src/nodemedic/engine.py`, `tests/test_engine.py` |
| F-011 — binary licences/SBOM | [Binary distribution record](m10-binary-distribution.md), `licenses/PYTHON-LICENSE.txt`, `licenses/PYINSTALLER-LICENSE.txt`, bundle assembly script |
| F-012 — input format detection | `src/nodemedic/parser.py`, `tests/test_parser.py`, `tests/test_cli.py` |
| F-013 — v0.1 source-only release | M8 distribution decision and [PR #8](https://github.com/BlackKiteLabsHQ/nodemedic/pull/8); no retroactive asset change |

This mapping provides repository-level evidence pointers. It does not establish that an independent reviewer or owner has approved every classification. Any separate originating issue references discovered during review should be added before M10-A is closed.

## Regression and verification evidence

M10-specific regression coverage is distributed across:

- tests/test_parser.py — format detection, parser acceptance, bounded input-size and structural-limit behavior.
- tests/test_scanner.py — incremental enumeration budget boundaries and symlinked file/directory exclusion.
- tests/test_measure_standalone.py — Linux process-specific RSS conversion and Windows peak-working-set helper behavior.
- tests/test_cli.py — report output symlink safety and controlled analysis-timeout reporting.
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
| Test evidence is tied to the exact current candidate | Open — latest branch-tip SHA is recorded in the validation report; rerun evidence pending |
| Traceability documentation reflects current code | Updated 2026-12-22; requires final review after remaining M10-F/D work |

## Next step

Complete the remaining accepted-finding reconciliation and keep M10-A open until each accepted item is linked to its source evidence and final disposition. M10-F and M10-D remain P0 release blockers.