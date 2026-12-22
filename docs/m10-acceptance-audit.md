# M10 Acceptance Audit — v0.2

**Audit date:** 2026-12-22  
**Repository:** BlackKiteLabsHQ/nodemedic  
**Audited branch:** `feature/m10-v0.2-planning`  
**Baseline:** M9 merge commit `d240541e9078591d53fa9cf6a087ba3e75c1b7080f0ed78d28f59261e9832615`  
**Branch comparison:** 22 commits ahead of `main`, 0 behind at audit time  
**Disposition:** **Implementation substantially advanced; not ready for milestone acceptance or release until exact-head CI and independent review gates are satisfied.**

This is an evidence-based documentation and source-inspection audit of the branch state available on 2026-12-22. It is not a penetration test, a human independent review, a clean-system binary test, or a fresh CI run against a verified branch-tip SHA. Statuses below distinguish implementation from acceptance evidence.

## Implementation update — 2026-12-22

This update supersedes the earlier implementation-state observations below where they conflict. The branch now contains:

- M10-F: bounded 10 MiB file reads; iterative limits of 128 JSON levels, 100,000 nodes, 200,000 links and 10,000 subgraph definitions; a 32-level nested-subgraph ceiling; a cooperative 15-second analyzer deadline; symlink-safe recursive scanning; atomic report output with output-symlink rejection; focused regression tests. See [security review](m10-security-review.md).
- M10-D: pinned PyInstaller 6.22.3 and hooks-contrib 2026.11; separate Windows x86-64 and Ubuntu 22.04/Linux x86-64 builds; binary smoke tests without Python on PATH and in a network-disabled Ubuntu container; license text, CycloneDX SBOM, checksums and build metadata assembly. See [binary distribution record](m10-binary-distribution.md). Build success is not established until both exact-head jobs pass.
- M10-H: packaging workflow push coverage expanded to `feature/**`; Python 3.12 added to test and packaging matrices; synthetic small/medium/large benchmark script and broad large-case budgets added. The benchmark and workflows still require exact-head execution evidence.
- Package version set to 0.2.0 for the candidate.

Remaining evidence gates:
- M10-A: reconcile every accepted v0.1 finding to its source issue/PR evidence and approve final dispositions.
- M10-B: seven synthetic M10 fixtures and six supplementary Comfyroll templates do not establish broad ComfyUI-version compatibility or independently reviewed expected results.
- M10-G: independent human reviewer is still not assigned; no AI review can substitute.
- M10-D/F/H: exact branch-tip tests, packaging, binary jobs and benchmark artifacts must pass. The CI definitions themselves are not proof of success.
- Owner acceptance and release authorization remain separate.

## 1. Executive assessment

M10 implementation has started. The branch contains parser/CLI/report changes, UI-format fixtures, v0.1 JSON golden fixtures, and related documentation. Earlier statements that M10 implementation had not started are stale.

The following are implemented or have a documented decision:

- **M10-B:** format detection and seven synthetic saved-UI fixture cases are present. This is limited synthetic structural coverage, not broad ComfyUI-version compatibility evidence.
- **M10-C:** API prompt analysis is explicitly deferred to the v0.3 backlog. Credible API-prompt-shaped input is heuristically classified and rejected as unsupported; no API analysis is a v0.2 requirement or claim.
- **M10-E:** an additive `format` report field and v0.1 golden-report comparisons are present. Final-candidate CI evidence still needs to be tied to the exact current branch tip.

The two outstanding P0 gates remain:

- **M10-F:** parser hardening is partial. A 10 MiB pre-read size check and controlled recursion failures exist, but the implementation does not yet establish the complete measured resource-boundary and adversarial-input requirements.
- **M10-D:** no standalone Windows/Linux binary build, clean-system offline test, binary licence review, SBOM, notices, or binary provenance package is present.

M10-G and M10-H also remain evidence-gated. No independent human reviewer is recorded, representative performance thresholds/results are not established, and the packaging workflow does not run on direct pushes to this M10 feature branch.

## 2. Acceptance matrix

| Work package / gate | Acceptance requirement | Evidence observed | Status |
|---|---|---|---|
| M10-A (P0) | Every accepted v0.1 finding fixed, tested, or explicitly deferred with rationale | Traceability register has 13 dispositions; source issue/PR evidence reconciliation and final owner disposition review remain outstanding | **PARTIAL** |
| M10-B (P0) | Supported saved-UI structures documented and covered by regression tests; no universal-version claim | Seven synthetic UI fixtures and CLI tests cover selected optional/unknown fields, groups, widget variants, node types and invalid field types; format contract documents limitations | **IMPLEMENTED — LIMITED EVIDENCE** |
| M10-C (conditional P1) | Complete feasibility decision and preserve safe unsupported-input handling; no API implementation required in v0.2 | Feasibility record documents separate data model and validation requirements; API-shaped JSON is heuristically classified and rejected, not analyzed | **COMPLETE — DEFERRED TO v0.3 BACKLOG** |
| M10-D (P0) | Standalone Windows and Linux binaries; clean supported systems; offline execution; licences, notices, SBOM, checksums and provenance | Pinned PyInstaller build and clean/offline smoke-test workflow added for Windows x86-64 and Ubuntu 22.04/Linux x86-64; notices, SBOM, checksums and provenance assembly added. Exact-head jobs not yet verified | **IMPLEMENTED — CI/ARTIFACT VERIFICATION PENDING** |
| M10-E (P0) | Preserve v0.1 JSON fields/types/meanings and diagnostic IDs; golden compatibility tests | Six v0.1 expected-report fixtures and CLI comparisons are present; `format` is documented as additive; exact final-tip CI remains unverified in this audit | **IMPLEMENTED — FINAL VERIFICATION PENDING** |
| M10-F (P0) | Measured byte, JSON nesting, node, link, subgraph-depth and resource limits; adversarial tests; offline/read-only/privacy and filesystem/output-path safety evidence | Actual bounded 10 MiB read; 128-level JSON cap; 100k node, 200k link, 10k definition and 32-level subgraph caps; cooperative 15-second analyzer deadline; symlink-safe scans; atomic report output; focused tests. Exact-head CI and independent review pending | **IMPLEMENTED — CI/REVIEW PENDING** |
| M10-G (P1) | Independent human review and representative, permission-cleared real-world evidence | Six M9 synthetic fixtures plus supplementary external Comfyroll inspection; no independent human reviewer or ground-truth-labelled M10 corpus is recorded | **OPEN / EVIDENCE-GATED** |
| M10-H (P1) | Supported CI/build matrix, performance evidence and release materials | Test/packaging matrices cover Python 3.10/3.12/3.14; packaging push covers `feature/**`; standalone build workflow and synthetic benchmark budgets added. Exact-head results and real-export performance evidence remain pending | **PARTIAL — VERIFICATION PENDING** |
| Owner/release gate | Final evidence review and explicit owner approval | No M10 acceptance approval; no merge/release authorization | **NOT APPROVED** |

## 3. Detailed findings

### 3.1 M10-A — corrective traceability

The existing register contains 13 entries, but it is not yet a complete acceptance record.

Corrections required in the register:

- F-004 must no longer state that no byte-size guard exists. The parser defines `MAX_INPUT_BYTES = 10 * 1024 * 1024` and checks `stat().st_size` before `read_text()`.
- F-004 remains open/partial because the pre-read metadata check is not a strict bounded read and does not address node count, link count, explicit subgraph depth, or execution-time/resource ceilings.
- F-012 (format detection) is implemented in the parser and exercised through public-path tests; it should not remain deferred to M10-B.
- F-003, F-011 and F-013 must distinguish the missing v0.2 binary deliverable from the intentionally source-only v0.1.0 release.
- The current test count must not be represented as a fresh branch-tip result unless a run is tied to the exact tip SHA.

M10-A remains partial until the register and all accepted v0.1 findings are reconciled against the actual issue/PR evidence and their final disposition is reviewed.

### 3.2 M10-B — ComfyUI saved UI format compatibility

The parser recognizes a saved UI workflow by a top-level `nodes` array, tolerates unknown fields, defaults absent/null links to an empty array, and reports selected malformed structures through the engine. The compatibility document explicitly states that its seven fixtures are synthetic and are not exports from identified ComfyUI versions.

This satisfies a limited implementation slice, not the full acceptance claim of broad ComfyUI compatibility. The owner-observed opening of six external Comfyroll templates is supplementary visual-open evidence only. It does not prove analyzer correctness, semantic correctness, or runtime execution.

Required before stronger compatibility claims:

- Record actual ComfyUI export/version provenance for additional permission-cleared examples.
- Expand coverage for real frontend serialization variants and edge cases.
- Have expected results reviewed independently.
- Keep runtime compatibility explicitly outside the static-analysis claim.

### 3.3 M10-C — API prompt JSON

The feasibility decision is complete. API prompt analysis is explicitly deferred to the v0.3 backlog and is not a v0.2 implementation requirement. API prompt JSON remains unsupported; current heuristic classification and controlled rejection (exit code 3) are retained. Detection is not comprehensive format recognition, and no API prompt validation is delivered.

### 3.4 M10-E — report contract

The compatibility implementation compares current reports with captured v0.1 fixtures after removing the additive `format` field. It covers clean, warning, error, invalid JSON, unreadable input and batch output cases.

The contract document should continue to describe this as a compatibility test against selected golden cases, not proof that every external consumer is compatible. Final CI must run on the exact candidate SHA.

### 3.5 M10-F — parser/security/resilience

Current implementation is recorded in [docs/m10-security-review.md](m10-security-review.md). It uses a bounded binary read (limit + 1), explicit JSON/graph/subgraph caps, a cooperative analyzer deadline, controlled decoder/analyzer errors, symlink-safe directory traversal, and atomic report output that rejects symlink destinations. Focused tests cover the new limits and path behavior. Exact-head CI and independent review remain required.

Open acceptance items:

- Replace or supplement the check-then-read pattern with a genuinely bounded read; account for file replacement/growth between metadata check and read.
- Establish measured and tested limits for node count, link count and subgraph traversal depth.
- Establish resource/time behavior for large or adversarial structures.
- Add adversarial tests for oversized arrays, high node/link counts, pathological reference patterns, truncated/invalid encodings, deep nesting and recursion.
- Review symlink behavior, directory traversal, output-path races, permissions and sensitive path/error disclosure.
- Verify offline operation with tests or system-level observation; source inspection alone is not proof of no outbound network access.
- Create and complete the required security/privacy review record.

No finding here should be described as a confirmed exploit without a reproducer. These are unmet acceptance requirements and hardening gaps.

### 3.6 M10-D — standalone binaries

The packaging selection and licensing review are documented in [docs/m10-binary-distribution.md](m10-binary-distribution.md). The branch now builds one-file PyInstaller binaries separately for Windows x86-64 and Ubuntu 22.04/Linux x86-64, assembles runtime licence texts, notices, SBOM, checksums and provenance, and defines clean/offline smoke tests. This is implementation, not verified acceptance: both target jobs must pass on the exact PR head. Startup time, binary size and RSS measurements still need to be recorded from successful artifacts; antivirus/signing and wider Linux compatibility remain limitations.

No release assets may be uploaded and no release published without separate owner approval.

### 3.7 M10-G/H — evidence and release readiness

- The M9 synthetic corpus remains a maintainer-authored regression set, not an independent oracle.
- External Comfyroll checks are supplementary; owner-confirmed visual-open results do not establish semantic or runtime correctness.
- An independent human reviewer remains unassigned/unrecorded; M10-G cannot be signed off until a qualified reviewer is identified and findings are dispositioned.
- A synthetic benchmark with explicit 100/5,000/20,000-node cases and 15-second/128-MiB large-case budgets is implemented. CI must produce artifacts on the exact head; real-export timings remain desirable additional evidence.
- Test and packaging workflows cover Python 3.10/3.12/3.14, and packaging push triggers include `feature/**`. Exact-head workflow results remain pending.

## 3.8 Explicit v0.3 deferred backlog

The following capabilities are outside M10/v0.2 and are recorded for consideration in a separately planned v0.3 release. They are not v0.2 acceptance criteria and are not authorization to implement them:

- API prompt JSON analysis and validation.
- NM501 missing/incomplete workflow metadata diagnostics.
- macOS binaries/platform support.
- Opt-in installed-environment or custom-node inventory.
- External metadata services and remote compatibility databases.
- Dependency installation, environment remediation and broad workflow portability management.
- Automatic workflow repair or modification.
- Runtime workflow execution, dynamic validation and custom-node execution/testing.
- Bundling ComfyUI, models, checkpoints, custom nodes or their dependencies.
- Telemetry, hosted analysis, workflow uploads or remote processing.
- PyPI publication; GitHub-only distribution remains the approved decision unless separately reviewed and approved.

Each item requires separate v0.3 planning, acceptance criteria and owner approval. Security, privacy, licensing and compatibility reviews apply where relevant.

## 4. Verification evidence and limits

- The branch comparison at audit time reported 22 commits ahead of `main`, 0 behind, with M9 merge commit `d240541e9078591d53fa9cf6a087ba3e75c1b7080f0ed78d28f59261e9832615` as the merge base.
- The prior independently inspected CI run for commit `2f2978c2d2f46de838bdcd829795784835f59a0d5328f8b28f1c54929ccb73fb` passed all four Ubuntu/Windows × Python 3.10/3.14 jobs, with 145 tests passing and one skipped in the local report. This is historical evidence for that commit only, not a fresh result for an unverified later branch tip.
- The current audit inspected source and documentation through the branch ref. It did not run code locally, perform a penetration test, monitor network traffic, build binaries, or obtain a human review.
- The branch comparison did not expose the current head SHA in the connector response. Therefore this document deliberately does not claim a fresh CI result for the exact current tip.

## 5. Release acceptance decision

**M10 is not accepted and is not ready for merge or release.**

The blocking P0 gates are M10-F and M10-D. M10-A requires traceability reconciliation. M10-E requires final-candidate CI verification. M10-G and M10-H remain open evidence gates. M10-C is acceptably deferred.

No application code or CI workflow is changed by this audit document. The packaging-trigger issue is recorded for implementation, not silently changed as part of this documentation correction.

## 6. Required next actions

1. Complete M10-F with strict bounded reads, measured graph limits, adversarial tests and a documented security/privacy review.
2. Complete M10-A traceability reconciliation against the accepted v0.1 finding sources.
3. Correct the packaging workflow trigger so M10 feature pushes receive packaging validation, then verify the workflow on this branch.
4. Complete the M10-D packaging comparison and licensing feasibility gate before selecting the binary toolchain.
5. Complete standalone builds and clean/offline system tests for declared Windows/Linux targets.
6. Obtain an independent human reviewer and expand permission-cleared real-world validation evidence.
7. Define and record representative performance measurements.
8. Run all required CI on the exact final candidate SHA and request owner review.

M10 implementation work, merging, tagging, publishing, and release-asset upload remain separately gated.