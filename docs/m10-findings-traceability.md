# M10-A — Corrective v0.1 Audit: Findings Traceability

**Milestone:** M10 — v0.2 corrective, compatibility and offline distribution  
**Work package:** M10-A (P0) — v0.1 findings and corrective audit  
**Branch:** feature/m10-v0.2-planning  
**Audit reconciliation:** 2026-12-24
**Status:** Repository owner approved all 13 proposed finding classifications and dispositions in full on 2026-12-24. M10-A owner disposition is **APPROVED / CLOSED**. On 2026-12-24, the owner also waived the independent human-review requirement for this v0.2 candidate and accepted the resulting evidence limitation: no blind review was performed and expected-result labels remain maintainer-authored and independently unverified. M10-G is **CLOSED BY OWNER WAIVER — LIMITATION ACCEPTED**; M10-J remains open. This is not independent validation or merge/release authorization.

## Method

Findings from v0.1 documentation, known limitations, code inspection, M7/M8/M9 reviews and accepted owner decisions are classified as corrected, no defect/by design, deferred, or still open. A finding is not complete merely because a work package is named as its owner: a correction needs implementation evidence and regression coverage, while a deferral needs an explicit rationale and known-limitation treatment.

This register is not a substitute for the complete M10 acceptance matrix in [docs/m10-acceptance-audit.md](m10-acceptance-audit.md).

## Findings register

| # | Finding | Evidence / current observation | Classification | Disposition | Status |
|---|---|---|---|---|---|
| F-001 | NM501 (missing/incomplete workflow metadata) is not implemented | Existing diagnostic catalogue and README continue to identify NM501 as unimplemented | Deferred feature | Defer to the v0.3 backlog; retain as an explicit v0.2 limitation | Deferred to v0.3 backlog |
| F-002 | API prompt JSON is not analyzed | M10-C feasibility record documents the separate data model and validation requirements; parser heuristically classifies credible API-shaped JSON and rejects it | Known limitation / future feature | Defer API prompt analysis to the v0.3 backlog; preserve safe rejection and do not claim support in v0.2 | Complete — deferred to v0.3 backlog |
| F-003 | No standalone Windows/Linux binaries | PyInstaller build workflow and bundle assembly scripts target Windows x86-64 and Ubuntu 22.04/Linux x86-64; both standalone jobs passed on verified head e9922254, and both bundles were manually inspected with all listed SHA-256 checks passing | Missing v0.2 deliverable | Both standalone jobs passed and generated artifacts were manually inspected | Implemented — historical candidate CI passed; post-audit exact-head CI passed on a581f699 |
| F-004 | Parser resource limits are incomplete | Bounded 10 MiB read; 128 JSON depth; 100k node, 200k link, 10k subgraph-definition and 32 subgraph-depth caps; cooperative 15-second analyzer deadline; incremental scandir batch traversal with entry/file/directory/depth/time ceilings; deterministic stack/enumeration regression tests | Security/resilience gap | Exact-head cross-platform CI passed on verified head e9922254; independent human review was not performed and the owner accepted this evidence limitation | Implemented — historical candidate CI passed; post-audit CI passed; independent-review limitation owner-accepted |
| F-005 | Python 3.12 is absent from the CI matrix | Test and packaging matrices include Python 3.10, 3.12 and 3.14; all six matrix jobs passed in both push- and PR-triggered runs on historical pre-hardening head e9922254; post-audit exact-head CI passed on a581f699 | CI coverage gap | All three Python versions passed on the verified PR head | Implemented — historical candidate CI passed; post-audit exact-head CI passed on a581f699 |
| F-006 | macOS is not tested | Current approved v0.2 scope excludes macOS binaries | Platform limitation | Defer macOS binaries to the v0.3 backlog; do not claim macOS support in v0.2 | Deferred to v0.3 backlog |
| F-007 | No approved performance thresholds or reproducible benchmark report | `scripts/benchmark_workflows.py` defines 100/5,000/20,000-node synthetic cases and large-case budgets of 15 seconds and 128 MiB Python-traced peak | Performance evidence gap | Six benchmark artifacts were uploaded by the exact-head test matrix; representative Linux/Python 3.10 artifact `17782414129` was inspected (100/5,000/20,000-node cases: 0.0020/0.0912/0.4095 seconds and 10.01/10.00/17.31 MiB Python-traced peak); real-export timings remain supplementary and unavailable for permission-cleared inputs | Implemented — exact-head benchmark artifacts generated and representative artifact inspected |
| F-008 | M9 independent human reviewer was not available | M9/M10 expected results remain maintainer-authored; no blind independent human review was performed | Governance/evidence limitation | Owner accepts the existing v0.2 regression and supplementary validation evidence for the intended scope; retain the explicit limitation that expected results are not independently verified | Owner-accepted limitation — M10-G closed by waiver |
| F-009 | Parser skips non-dict node entries during normalization | Engine validates raw source and reports NM101; regression test exists | By design / no defect identified | Preserve parser/engine boundary; no code correction required | No defect |
| F-010 | Parser skips malformed link entries during normalization | Engine validates raw source and reports NM301; regression test exists | By design / no defect identified | Preserve parser/engine boundary; no code correction required | No defect |
| F-011 | No SBOM or licence review for bundled dependencies | PyInstaller/CPython licensing decision documented; build script copies Python and PyInstaller licence texts and emits CycloneDX SBOM/notices; standalone workflow validates generated SBOMs against the official CycloneDX 1.6 JSON schema | Missing v0.2 distribution evidence | Both exact-head standalone jobs passed CycloneDX 1.6 schema validation; both downloaded bundles contain the expected licence notices and SBOM, and every listed checksum was verified; final owner/licence review remains required | Implemented — exact-head schema validation and manual bundle/checksum inspection passed |
| F-012 | No input format detection | Parser implements _detect_format() and _looks_like_api_prompt(); public-path and CLI tests assert saved_ui_workflow, api_prompt and unknown cases | Implemented enhancement | Retain heuristic limitations in documentation; do not imply exhaustive detection | Implemented — verification in M10-B/E |
| F-013 | v0.1.0 release has no attached build artifacts | v0.1.0 was intentionally a source/tag release under the approved GitHub-only distribution decision | By design for v0.1 | No retroactive v0.1 change; v0.2 assets remain separately approval-gated | No defect |

## Classification summary

| Classification | Count |
|---|---:|
| Deferred feature / limitation | 2 (F-001, F-002) |
| Implemented corrective deliverables | 5 (F-003, F-004, F-005, F-007, F-011) |
| Accepted independent-review evidence limitation | 1 (F-008; M10-G owner waiver) |
| Deferred by approved platform scope | 1 (F-006) |
| By design / no defect | 2 (F-009, F-010) |
| Implemented enhancement | 1 (F-012) |
| By design for v0.1 | 1 (F-013) |
| **Total** | **13** |

## Source evidence mapping

A repository-wide GitHub issue search returned no standalone issue records for this project. The historical acceptance trail is therefore represented by merged milestone PRs #1–#9 and the associated repository documentation, not by issue IDs. The mapping below reconciles each register entry to the strongest available source record. This is a source-evidence mapping, not owner approval of every final disposition.

| Finding | Source-of-truth evidence |
|---|---|
| F-001 — NM501 metadata completeness | [PR #1](https://github.com/BlackKiteLabsHQ/nodemedic/pull/1) initial diagnostic scope; [diagnostic catalogue](diagnostics.md), [README limitations](../README.md), v0.3 deferred backlog |
| F-002 — API prompt JSON | [PR #1](https://github.com/BlackKiteLabsHQ/nodemedic/pull/1) saved-UI input boundary; [M10-C feasibility record](m10-api-json-feasibility.md), parser format-detection tests |
| F-003 — standalone binaries | [PR #8](https://github.com/BlackKiteLabsHQ/nodemedic/pull/8) GitHub-only distribution decision; approved v0.2 scope in [M10 plan](m10-plan.md), [binary distribution record](m10-binary-distribution.md), standalone CI workflow |
| F-004 — parser resource limits | M10 approved scope in [M10 plan](m10-plan.md); `src/nodemedic/parser.py`, `src/nodemedic/engine.py`, [security review](m10-security-review.md), parser/CLI regression tests |
| F-005 — Python 3.12 CI coverage | [PR #6](https://github.com/BlackKiteLabsHQ/nodemedic/pull/6) original supported CI matrix; current `.github/workflows/tests.yml` and `.github/workflows/packaging.yml` |
| F-006 — macOS support | [PR #6](https://github.com/BlackKiteLabsHQ/nodemedic/pull/6) supported-platform validation boundary; [PR #8](https://github.com/BlackKiteLabsHQ/nodemedic/pull/8) distribution decision; approved v0.2 non-goals in [M10 plan](m10-plan.md) and v0.3 backlog |
| F-007 — performance evidence | [PR #9](https://github.com/BlackKiteLabsHQ/nodemedic/pull/9) M9 validation/performance scope; `scripts/benchmark_workflows.py` and benchmark step in the Tests workflow |
| F-008 — independent reviewer | [PR #9](https://github.com/BlackKiteLabsHQ/nodemedic/pull/9) and [M9 findings](m9-findings.md); reviewer remains unassigned |
| F-009 — malformed node normalization | [PR #1](https://github.com/BlackKiteLabsHQ/nodemedic/pull/1) initial parser/engine boundary; [PR #2](https://github.com/BlackKiteLabsHQ/nodemedic/pull/2) malformed node/link hardening; `src/nodemedic/parser.py`, `src/nodemedic/engine.py`, `tests/test_engine.py` |
| F-010 — malformed link normalization | [PR #2](https://github.com/BlackKiteLabsHQ/nodemedic/pull/2) malformed/unhashable link-reference and six-field link validation; `src/nodemedic/parser.py`, `src/nodemedic/engine.py`, `tests/test_engine.py` |
| F-011 — binary licences/SBOM | [PR #8](https://github.com/BlackKiteLabsHQ/nodemedic/pull/8) distribution/licensing controls; [binary distribution record](m10-binary-distribution.md), `licenses/PYTHON-LICENSE.txt`, `licenses/PYINSTALLER-LICENSE.txt`, bundle assembly script |
| F-012 — input format detection | M10 approved scope in [M10 plan](m10-plan.md), [PR #10](https://github.com/BlackKiteLabsHQ/nodemedic/pull/10), `src/nodemedic/parser.py`, `tests/test_parser.py`, `tests/test_cli.py` |
| F-013 — v0.1 source-only release | [PR #8](https://github.com/BlackKiteLabsHQ/nodemedic/pull/8) approved GitHub-only distribution decision; no retroactive asset change |

The source mapping is reconciled to the available merged PR history; no separate issue IDs exist to add. The repository owner approved all 13 classifications and dispositions on 2026-12-24. This closes M10-A only; independent human implementation/expected-result review remains a separate M10-G gate.

## Regression and verification evidence

M10-specific regression coverage is distributed across:

- tests/test_parser.py — format detection, parser acceptance, bounded input-size and structural-limit behavior.
- tests/test_scanner.py — incremental enumeration budget boundaries and symlinked file/directory exclusion.
- tests/test_measure_standalone.py — Linux process-specific RSS conversion and Windows peak-working-set helper behavior.
- tests/test_cli.py — report output symlink safety and controlled analysis-timeout reporting.
- tests/test_cli.py — format reporting, API rejection, v0.1 golden-report comparisons and batch compatibility.
- tests/test_engine.py — malformed node/link structure and diagnostic behavior.
- tests/fixtures/expected-v01/ — captured v0.1 JSON report expectations.

Exact-head verification for commit `e9922254cc52aaa7f891ed5f93cc3f2111761390f8aed8f1ff70f7fecd877620` is recorded in [M10 validation report](m10-validation-report.md): push and PR workflows each passed six test jobs, six packaging jobs and two standalone jobs. The local Python 3.14.4 suite also passed 176 tests; the extended standalone CLI smoke test passed on both platforms.

## M10-A exit criteria check

| Criterion | Status |
|---|---|
| Every accepted finding has a disposition | Complete — repository owner approved all 13 classifications and dispositions on 2026-12-24; F-008 remains open under the separate M10-G independent-review gate |
| Confirmed corrections have regression coverage | Partial — existing tests cover identified parser/engine behavior; no claim that all accepted v0.1 findings were reproduced |
| Deferred items have owner-facing rationale | Complete for F-001, F-002 and F-006 as v0.3 backlog deferrals, and F-013 as a v0.1 release decision |
| Test evidence is tied to the verified candidate | Complete for verified head `e9922254`; the documentation/build-notice changes and expanded binary smoke test passed exact-head push and PR CI |
| Traceability documentation reflects current code | Complete for this owner-disposition record; technical evidence and limitations remain as documented |

## Next step

The source mapping to merged PR history is complete and the owner has approved all 13 final classifications/dispositions. M10-A is closed. F-008 remains open under M10-G pending independent human review; M10-J remains a separate owner-acceptance gate.

## Supplemental code audit — 2026-12-24

A follow-up source audit after the a581f699 verification found four additional issues outside the original 13-finding register:

| Area | Confirmed gap | Correction | Regression/evidence |
|---|---|---|---|
| Parser resource accounting | The iterator excluded every `subgraphs` key from generic traversal, including malformed non-array values. Nested data under such a value could bypass JSON-depth and aggregate-entry checks. | Generic traversal now includes malformed non-array values; valid arrays continue through the dedicated bounded subgraph path. | `test_malformed_subgraphs_value_is_still_counted` |
| Batch report safety | If directory enumeration stopped early, an existing `--output` path not among the discovered candidates could still be replaced even though it might be an undiscovered workflow or hard-link alias. | When enumeration is incomplete and the output path already exists, report writing is refused; partial results remain available on stdout. | `test_incomplete_enumeration_refuses_existing_output_path` |
| Standalone bundle integrity | The smoke validator verified manifest coverage but did not independently require the executable and all documented distribution notices/provenance files, and did not reject Windows drive/ADS or reserved-name paths in the manifest. | Require the executable and documented bundle files; reject unsafe cross-platform manifest paths before hashing. | Extended standalone smoke test; exact-head workflow pending |
| Build-directory safety | Standalone assembly rejected a symlinked output directory but did not reject a symlinked `dist` parent before cleanup. | Refuse a symlinked `dist` parent. | Standalone workflow verification pending |

The JSON contract document also contained a duplicated `scan_errors` table row; the duplicate was removed and the incomplete-enumeration output rule documented.

These are supplemental audit findings, not additions to or reclassification of the original 13 entries. They do not change the 13/13 classification arithmetic or close M10-A. Exact-head source head `098c2708432bc90ab457c5e5140b07212e0989cd0b85e723526429f0e173d94e` passed push and PR Tests (6/6 each; 204 tests), Packaging validation (6/6 each) and Standalone binaries (2/2 each). Run IDs and artifact digests are recorded in [the validation report](m10-validation-report.md). M10-A owner disposition, M10-G independent human review and M10-J explicit owner acceptance remain open.


## Owner disposition approval — 2026-12-24

**Decision:** The repository owner approved all 13 proposed classifications and dispositions in full, including the stated limitations. This is the authoritative M10-A owner disposition record and supersedes earlier statements in this document that owner disposition was pending.

| Finding | Owner-approved classification and disposition |
|---|---|
| F-001 | **Deferred feature.** Defer NM501 metadata completeness to v0.3; retain the limitation in v0.2 documentation. |
| F-002 | **Deferred feature / known limitation.** Defer API prompt JSON analysis to v0.3; retain heuristic detection and controlled rejection in v0.2; do not claim API analysis support. |
| F-003 | **Implemented corrective deliverable.** Windows x86-64 and Linux x86-64 standalone binaries are implemented and have recorded build/packaging/smoke evidence. |
| F-004 | **Implemented corrective deliverable with limitation.** Parser and scanner resource controls, limits, timeouts and regression coverage are implemented. Internal scan errors still use a file-shaped `ScanResult`; the external batch contract separates scan-level errors, but there is no full internal model redesign. |
| F-005 | **Implemented corrective deliverable.** Python 3.10, 3.12 and 3.14 are covered by the Ubuntu/Windows CI matrix. |
| F-006 | **Deferred platform.** Defer macOS binaries/support to v0.3; do not claim v0.2 macOS support. |
| F-007 | **Implemented performance evidence with limitation.** Synthetic benchmark cases, thresholds and CI artifacts are accepted; real-world performance evidence remains limited. |
| F-008 | **Accepted finding with evidence limitation.** No independent blind review was performed; the owner waived the requirement for this v0.2 candidate and accepted the unverified maintainer-authored expected-result limitation under M10-G. |
| F-009 | **No defect identified.** Engine validation handles malformed non-dictionary node entries and reports NM101; no parser normalization change is required. |
| F-010 | **No defect identified.** Engine validation handles malformed link entries and reports NM301; no parser normalization change is required. |
| F-011 | **Implemented distribution evidence with limitation.** SBOM generation/schema validation, licence notices and checksum verification are implemented. Final owner review of redistribution obligations remains separate. |
| F-012 | **Implemented enhancement.** Input-format detection distinguishes saved UI workflows, API-shaped prompts and unknown formats; heuristic limitations remain documented. |
| F-013 | **No defect under approved policy.** v0.1.0 remains a source/tag-only release under the approved GitHub-only distribution policy; no retroactive binary assets are required. |

**Classification arithmetic (13 total):** 5 implemented corrective deliverables (F-003, F-004, F-005, F-007, F-011); 2 deferred features/limitations (F-001, F-002); 1 deferred platform (F-006); 2 no-defect findings (F-009, F-010); 1 implemented enhancement (F-012); 1 no-defect-by-policy finding (F-013); and 1 accepted finding with an owner-accepted independent-review evidence limitation (F-008). The independent blind review was not performed. These categories describe the 13 finding dispositions and do not imply that all M10 acceptance gates are closed.

**Gate state after owner decisions:**
- **M10-A: APPROVED / CLOSED** — all 13 owner dispositions accepted.
- **M10-G: CLOSED BY OWNER WAIVER — LIMITATION ACCEPTED** — no independent blind review was performed; the owner accepts the existing v0.2 evidence and the unverified expected-result limitation. F-008 remains visible as this evidence limitation.
- **M10-J: OPEN** — explicit overall owner acceptance of M10 has not been given.
- **Merge/release: NOT AUTHORIZED** — PR #10 remains draft and unmerged; no tag, release publication or release-asset upload is authorized.


## Owner M10-G disposition — 2026-12-24

The repository owner confirmed that no suitably qualified independent reviewer is available and approved replacing the independent-review requirement with an owner-accepted limitation for this v0.2 candidate.

The existing maintainer-authored synthetic corpus, automated regression tests and supplementary validation are accepted as sufficient for the intended v0.2 scope. The blind assessment was not performed. Expected-result labels remain maintainer-authored and independently unverified. This is an owner waiver, not an independent review or an independent validation result. No accuracy percentage or broader compatibility claim is created by this decision.

M10-G is closed by owner waiver with the limitation accepted. M10-J remains a separate, open owner-acceptance decision. Merge and release remain unauthorized.