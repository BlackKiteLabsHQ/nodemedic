# M10 Acceptance Audit — v0.2

**Audit date:** 2026-12-22
**Repository:** BlackKiteLabsHQ/nodemedic
**Audited branch:** `feature/m10-v0.2-planning`
**Baseline:** M9 merge commit `d240541e9078591d53fa9cf6a087ba3e75c1b7080f0ed78d28f59261e9832615`
**Branch comparison:** 22 commits ahead of `main`, 0 behind at audit time
**Disposition:** **Implementation substantially advanced; not ready for milestone acceptance or release until exact-head CI and independent review gates are satisfied.**

**Evidence update — 2026-12-24:** Nine owner-supplied workflow files were checked locally. Their subgraph object-link serialization exposed an M10-B gap; a local correction and regression tests now pass the corpus and 176-test suite. The corpus provenance and independent expected-result review remain pending, and the local patch has not been verified by exact-head CI. See [M10 validation report](m10-validation-report.md).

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

The current implementation status is:

- **M10-B:** format detection and seven synthetic saved-UI fixture cases are present. This is limited synthetic structural coverage, not broad ComfyUI-version compatibility evidence.
- **M10-C:** API prompt analysis is explicitly deferred to the v0.3 backlog. Credible API-prompt-shaped input is heuristically classified and rejected as unsupported; no API analysis is a v0.2 requirement or claim.
- **M10-D:** pinned PyInstaller standalone build pipelines and license/SBOM/checksum/provenance assembly are implemented for Windows x86-64 and Ubuntu 22.04/Linux x86-64. Exact-head builds and artifact inspection are pending.
- **M10-E:** an additive `format` report field and v0.1 golden-report comparisons are implemented. Exact-head CI evidence is pending.
- **M10-F:** bounded reads, structural resource ceilings, cooperative per-workflow and batch deadlines, batch file/directory/depth caps, symlink-safe scans and atomic report output are implemented with focused tests. Exact-head CI and independent review are pending.
- **M10-H:** Python 3.10/3.12/3.14 test and packaging matrices, feature-branch packaging triggers and synthetic performance benchmarks are implemented. Exact-head results and artifact inspection are pending.

M10-A final owner disposition review, M10-G independent human review, and M10-J owner acceptance remain open. M10-B evidence remains limited; no broad ComfyUI-version or accuracy claim is made.

## 2. Acceptance matrix

| Work package / gate | Acceptance requirement | Evidence observed | Status |
|---|---|---|---|
| M10-A (P0) | Every accepted v0.1 finding fixed, tested, or explicitly deferred with rationale | Traceability register has 13 dispositions; source issue/PR evidence reconciliation and final owner disposition review remain outstanding | **PARTIAL** |
| M10-B (P0) | Supported saved-UI structures documented and covered by regression tests; no universal-version claim | Seven synthetic UI fixtures plus nine owner-supplied exploratory workflows; object-form subgraph links identified and corrected in the current local working tree; provenance and independent expected-result review remain pending | **IMPLEMENTED — LIMITED EVIDENCE; LOCAL FIX NOT CI-VERIFIED** |
| M10-C (conditional P1) | Complete feasibility decision and preserve safe unsupported-input handling; no API implementation required in v0.2 | Feasibility record documents separate data model and validation requirements; API-shaped JSON is heuristically classified and rejected, not analyzed | **COMPLETE — DEFERRED TO v0.3 BACKLOG** |
| M10-D (P0) | Standalone Windows and Linux binaries; clean supported systems; offline execution; licences, notices, SBOM, checksums and provenance | Pinned PyInstaller build and clean/offline smoke-test workflow added for Windows x86-64 and Ubuntu 22.04/Linux x86-64; notices, SBOM, checksums and provenance assembly added. Exact-head jobs not yet verified | **IMPLEMENTED — CI/ARTIFACT VERIFICATION PENDING** |
| M10-E (P0) | Preserve v0.1 JSON fields/types/meanings and diagnostic IDs; golden compatibility tests | Six v0.1 expected-report fixtures and CLI comparisons are present; `format` is documented as additive; exact final-tip CI remains unverified in this audit | **IMPLEMENTED — FINAL VERIFICATION PENDING** |
| M10-F (P0) | Measured byte, JSON nesting, node, link, subgraph-depth and resource limits; adversarial tests; offline/read-only/privacy and filesystem/output-path safety evidence | Actual bounded 10 MiB read; 128-level JSON cap; 100k node, 200k link, 10k definition and 32-level subgraph caps; cooperative 15-second analyzer deadline; symlink-safe scans; atomic report output; focused tests. Exact-head CI and independent review pending | **IMPLEMENTED — CI/REVIEW PENDING** |
| M10-G (P1) | Independent human review and representative, permission-cleared real-world evidence | Six M9 synthetic fixtures plus supplementary external Comfyroll inspection; no independent human reviewer or ground-truth-labelled M10 corpus is recorded | **OPEN / EVIDENCE-GATED** |
| M10-H (P1) | Supported CI/build matrix, performance evidence and release materials | Test/packaging matrices cover Python 3.10/3.12/3.14; packaging push covers `feature/**`; standalone build workflow and synthetic benchmark budgets added. Exact-head results and real-export performance evidence remain pending | **PARTIAL — VERIFICATION PENDING** |
| M10-I (P1) | Release notes, support matrix, known limitations, rollback/recovery, release checklist and exact evidence records | [Release checklist](m10-release-checklist.md) and [validation report](m10-validation-report.md) added; final CI URLs, artifact values and reviewer sign-off remain pending | **PARTIAL — EVIDENCE PENDING** |
| M10-J (P1) | Owner reviews complete evidence and explicitly accepts PR/release gates | Draft PR #10 exists; owner acceptance and separate merge/release approvals have not been recorded | **OPEN — OWNER REVIEW REQUIRED** |
| Owner/release gate | Final evidence review and explicit owner approval | No M10 acceptance approval; no merge/release authorization | **NOT APPROVED** |

## 3. Detailed findings

### 3.1 M10-A — corrective traceability

The existing register contains 13 entries, but it is not yet a complete acceptance record.

The 13-entry register has been refreshed against the current implementation. F-003/F-004/F-005/F-007/F-011 now distinguish implemented controls from exact-head verification; F-001/F-002/F-006 remain explicit v0.3 deferrals; F-009/F-010 remain by-design findings; F-012 is implemented; F-013 remains the approved source-only v0.1 release decision.

M10-A remains partial until every entry is mapped to its originating v0.1 issue, PR, release note or accepted decision and the final disposition is reviewed. No unresolved v0.1 issue is silently reclassified as a v0.3 feature.

### 3.2 M10-B — ComfyUI saved UI format compatibility

The parser recognizes a saved UI workflow by a top-level `nodes` array, tolerates unknown fields, defaults absent/null links to an empty array, and reports selected malformed structures through the engine. Seven synthetic fixtures remain the deterministic regression basis. An owner-supplied exploratory corpus of nine workflow files additionally exposed object-form links inside subgraph definitions; the local working tree now normalizes that representation for validation and retains array-only root-graph handling. This correction has passed local regression and corpus checks but has not yet passed exact-head CI.

This remains limited evidence, not the full acceptance claim of broad ComfyUI compatibility. The nine owner-supplied files are supplementary exploratory evidence only: their upstream provenance, export versions, redistribution permissions and independent expected-result labels are not recorded. The six external Comfyroll templates remain supplementary visual-open evidence only. Neither corpus proves broad analyzer accuracy, semantic correctness or runtime execution.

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

Residual acceptance evidence:

- Exact-head cross-platform tests must pass the new bounded-read, structural-cap, symlink and timeout regression tests.
- The cooperative deadline is checked at traversal boundaries and cannot interrupt a single long-running Python/C operation.
- Offline behavior is tested in the standalone Linux workflow using a network-disabled container; this is not a packet-capture audit.
- No fuzzing campaign, penetration test or independent security review is claimed.
- The security/privacy review and residual limitations are recorded in [docs/m10-security-review.md](m10-security-review.md).

No finding here is described as a confirmed exploit without a reproducer.

### 3.6 M10-D — standalone binaries

The packaging selection and licensing review are documented in [docs/m10-binary-distribution.md](m10-binary-distribution.md). The branch now builds one-file PyInstaller binaries separately for Windows x86-64 and Ubuntu 22.04/Linux x86-64, assembles runtime licence texts, notices, SBOM, checksums and provenance, and defines clean/offline smoke tests. This is implementation, not verified acceptance: both target jobs must pass on the exact PR head. The standalone workflow now records binary size, first-invocation latency and peak working set/RSS in `PERFORMANCE.json`; the exact-head artifact values still need inspection. Antivirus/signing and wider Linux compatibility remain limitations.

No release assets may be uploaded and no release published without separate owner approval.

### 3.7 M10-G/H — evidence and release readiness

- The M9 synthetic corpus remains a maintainer-authored regression set, not an independent oracle.
- External Comfyroll checks are supplementary; owner-confirmed visual-open results do not establish semantic or runtime correctness.
- An independent human reviewer remains unassigned/unrecorded; M10-G cannot be signed off until a qualified reviewer is identified and findings are dispositioned.
- A synthetic benchmark with explicit 100/5,000/20,000-node cases and 15-second/128-MiB large-case budgets is implemented. CI must produce artifacts on the exact head; real-export timings remain desirable additional evidence.
- Test and packaging workflows cover Python 3.10/3.12/3.14, and packaging push triggers include `feature/**`. Exact-head workflow results remain pending.

## 3.8 M10-I/J — release hardening and owner review

The [release hardening checklist](m10-release-checklist.md), [candidate support matrix](m10-support-matrix.md), [draft release notes](release-notes-v0.2.0-draft.md) and [validation report](m10-validation-report.md) are now present. They are working records, not completed approvals. Exact-head workflow URLs, binary performance values, independent human reviewer sign-off and final owner dispositions must be entered before M10-I/J can close. No merge, tag, release publication or asset upload is authorised by this PR.

## 3.8 Explicit v0.3 deferred backlog

The following capabilities are outside M10/v0.2 and are recorded for consideration in a separately planned v0.3 release. They are not v0.2 acceptance criteria and are not authorization to implement them:

- API prompt JSON analysis and validation.
- NM501 missing/incomplete workflow metadata diagnostics.
- macOS binaries/platform support.
- Opt-in installed-environment or custom-node inventory.
- External metadata services and remote compatibility databases.
- Dependency installation, environment remediation and broad workflow portability management.
- Model/checkpoint dependency extraction and model path/portability checks.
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

The implementation portions of M10-D and M10-F are present, but exact-head CI and artifact verification remain P0 acceptance gates. M10-A requires source evidence reconciliation. M10-E requires final-candidate CI verification. M10-G remains open pending an independent human reviewer. M10-H requires exact-head CI/benchmark artifact inspection and real-export evidence. M10-I requires final release evidence and docs review; M10-J requires explicit owner acceptance. M10-C is acceptably deferred.

No application code or CI workflow is changed by this audit document. The packaging-trigger issue is recorded for implementation, not silently changed as part of this documentation correction.

## 6. Required next actions

1. Verify exact-head tests, packaging validation and both standalone binary jobs; inspect SBOM, notices, checksums and offline smoke-test artifacts.
2. Complete M10-A source issue/PR/release-decision reconciliation and owner disposition review.
3. Obtain an independent human reviewer for parser/rule behavior and expected-result labels; record findings and disposition.
4. Review benchmark artifacts and record binary size, startup time and process RSS; add real-export timings where permission-cleared evidence is available.
5. Request final owner acceptance only after the evidence gates above are satisfied.

M10 implementation work, merging, tagging, publishing, and release-asset upload remain separately gated.

## 7. Implementation and verification addendum — 2026-12-23

This addendum records corrections made after the 2026-12-22 source inspection. It does not supersede historical audit statements; those statements describe the branch state at their stated audit time.

### Corrections implemented

- **Scanner enumeration:** replaced recursive `os.walk()` and non-recursive `list(Path.iterdir())` with incremental `os.scandir()` iterators. The scanner enforces its aggregate-entry and time budgets as entries are yielded, caps candidate paths at `MAX_SCAN_FILES`, preserves case-insensitive JSON matching, and excludes symlinks without following them.
- **Scanner regression tests:** added deterministic tests for recursive and non-recursive enumeration that instrument yielded entries and prove the scanner stops at the entry limit rather than consuming the full directory listing.
- **Parser stack regression:** added a `_stack_observer` test for wide arrays and dictionaries, asserting maximum traversal stack size remains bounded independently of collection width.
- **Standalone measurement:** Linux peak RSS now requires the process-specific `wait4()` resource record; it no longer silently falls back to cumulative `RUSAGE_CHILDREN`. Added focused Linux unit-conversion and Windows peak-working-set/handle-cleanup tests.
- **SBOM validation:** pinned `jsonschema` in the standalone build requirements, added a validator for CycloneDX 1.6 JSON, and made official schema validation a required step in both standalone build jobs.

### Verification status

- Earlier successful workflows on commit `506529850fe21b5133306f8b6054b0d81a1aecf78962a1e34c65b2de628ed99c` do not verify the later scanner cap, documentation or PR-description updates.
- The final source/documentation SHA and its exact-head workflow results must be recorded after the last branch update. Do not treat queued or prior-commit jobs as final evidence.
- The current candidate remains unaccepted. Independent human review, final M10-A owner disposition and explicit owner acceptance remain open.

### Updated disposition

The prior scanner enumeration finding is addressed in implementation, with deterministic regression tests added. Parser stack behavior now has the promised observer-based regression assertion. Linux/Windows measurement helper tests have been added. SBOM schema validation is wired into the standalone workflow. These corrections remain **implemented, not accepted**, until exact-head CI and artifact validation pass.


## 8. Exact-head verification update — 2026-12-24

This addendum supersedes earlier statements in this audit that the local subgraph-link correction had not been committed, pushed or verified by exact-head CI. The historical sections above retain their original audit-time context.

- **Verified PR head:** `1ec291efb8cf2c802209df55427253eb0abbe6e0b0adba031aaa117c6adf5029`.
- **Commit:** `fix(m10): support object-form subgraph links`.
- **Branch:** `feature/m10-v0.2-planning`; pushed to origin. PR #10 remains open.
- **Local checks before commit:** 176 tests passed; compile check passed; documentation checks passed for 21 Markdown files; `git diff --check` passed.
- **Exact-head push CI:** Tests run 349 (`51614450255`) passed all six Ubuntu/Windows × Python 3.10/3.12/3.14 jobs; Packaging validation run 190 (`51614450326`) passed all six jobs; Standalone binaries run 147 (`51614450272`) passed both Windows x86-64 and Linux x86-64 jobs.
- **Exact-head PR CI:** Tests run 350 (`51614456663`), Packaging validation run 191 (`51614457369`), and Standalone binaries run 148 (`51614456852`) also completed successfully.
- **Standalone evidence:** Both platform build jobs completed SBOM schema validation, checksum verification, and their platform-specific smoke test. Build artifacts were uploaded by CI; a separate human review of artifact contents and measured performance values is still required before M10-D artifact acceptance.
- **Workflow warnings:** GitHub reported Node.js 20 deprecation annotations for the pinned setup-python and upload-artifact actions, which were forced onto Node.js 24 by the runner. These warnings did not fail the workflows and should be addressed in a future workflow-maintenance change.

### Updated acceptance interpretation

M10-B's object-form subgraph-link correction is now committed, pushed and exact-head CI-verified. This closes the specific code/CI verification gap for that correction; it does **not** establish broad ComfyUI-version compatibility, independent expected-result accuracy, semantic correctness, or runtime compatibility.

The nine owner-supplied workflow files remain supplementary exploratory evidence. Their per-file source/version/permission/sanitisation register is [docs/m10-workflow-provenance.md](m10-workflow-provenance.md). Original source and author, backend ComfyUI release, redistribution permission and complete sanitisation remain unverified. M10-G therefore remains open/evidence-gated.

M10-A source issue/PR reconciliation, independent human review, final artifact/performance inspection, M10-I evidence review and explicit M10-J owner acceptance remain open. **M10 is not accepted; PR #10 is not approved for merge; no release or asset publication is authorised.**


### 3.8 Owner workflow provenance and model-licence clarification — 2026-12-24

The owner clarified that seven of the nine supplied exploratory workflows were taken from ComfyUI templates, while `2xUpscale.json` and `txt2img.json` were manually assembled by the owner. This is owner-reported provenance. The exact seven template identities, authors, source URLs, export dates and backend ComfyUI versions remain unverified.

The upstream Xintao Real-ESRGAN repository and the separate ai-forever implementation repository both publish BSD-3-Clause licences. The exact `RealESRGAN_x2.pth` checkpoint referenced by `2xUpscale.json` is hosted in `ai-forever/Real-ESRGAN`; its model card links to the ai-forever implementation, and the inspected file page provides SHA-256 `c830d067d54fc767b9543a8432f36d91bc2de313584e8bbfe4ac26a47339e899` but does not display an explicit checkpoint licence. This is a credible likely project-level BSD-3-Clause basis, but not definitive asset-specific clearance. The distinct digest `49fafd45f8fd7aa8d31ab2a22d14d91bc2de313584e8bbfe4ac26a47339e899` belongs to `RealESRGAN_x2plus.pth`, not the filename referenced by this workflow. The `DreamShaper_8_pruned.safetensors` reference also lacks exact-file/hash matching to the public DreamShaper 8 model card. Separately, the official `Comfy-Org/workflow_templates` repository is MIT-licensed, but the seven supplied template-derived files have not all been matched to exact repository files/commits.

**Acceptance disposition:** M10-G remains open. Do not add the raw workflows or model binaries to the repository, packages or release assets. Record and verify licences per exact workflow, model checkpoint, custom-node implementation and other third-party component before any redistribution. See [M10 workflow provenance register](m10-workflow-provenance.md), Section 8.


### 3.9 Expanded model and custom-node licence review — 2026-12-24

A dependency inventory of the nine raw workflows found material model-level restrictions. The UltraTex workflow references FLUX.2 Klein 9B and associated UltraTex weights; BFL and the Comfy-Org repackaged model card identify the FLUX Non-Commercial License. The OneReward workflow references a FLUX.1 Fill Dev derivative; BFL lists the base under its FLUX.1-dev Non-Commercial License, and the Comfy-Org OneReward repackaged model card declares CC-BY-NC-4.0. The DreamShaper checkpoint is exactly named in Lykon's official Hugging Face repository, but the repository metadata says `license: other`; the Civitai version-8 record reports commercial use as `Rent`, not unrestricted. The exact RealESRGAN x2 checkpoint has likely BSD-3-Clause project provenance via ai-forever, but the individual file page does not explicitly declare a licence.

Several other dependencies have permissive Apache-2.0/MIT model-card evidence (Qwen Image/ControlNets/Lightning, ACE-Step repackaged files, Wan2.2, UMT5, Z-Image Turbo and BiRefNet), but exact local hashes/revisions and upstream coverage are not yet proven. The `UltimateSDUpscale` custom-node repository declares GPL-3.0; other non-core node classes remain unmapped to exact package revisions.

**Acceptance consequence:** the nine-workflow corpus is **not cleared for public redistribution or commercial bundling**. Keep raw workflows and model binaries outside the repository and release assets. M10-G remains open pending exact asset hashes, immutable upstream revisions, applicable licence texts, node-package mapping and permission review. See [M10 workflow provenance register](m10-workflow-provenance.md), Sections 8–9.
