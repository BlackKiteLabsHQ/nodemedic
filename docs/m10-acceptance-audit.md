# M10 Acceptance Audit — v0.2

**Original audit date:** 2026-12-22
**Current evidence update:** 2026-12-24 (including owner M10-A disposition approval)
**Repository:** BlackKiteLabsHQ/nodemedic
**Audited branch:** `feature/m10-v0.2-planning`
**Baseline:** M9 merge commit `d240541e9078591d53fa9cf6a087ba3e75c1b7080f0ed78d28f59261e9832615`
**Branch comparison:** 22 commits ahead of `main`, 0 behind at audit time
**Historical disposition at the 2026-12-22 audit point:** Implementation substantially advanced; exact-head CI and independent review gates were then outstanding. The current disposition is in the final “Current audit update” section, which supersedes historical status statements.

**Historical evidence update — 2026-12-24, before the verified implementation head:** Nine mixed-origin supplementary workflow samples were checked locally. Their subgraph object-link serialization exposed an M10-B gap; the correction and regression tests were subsequently committed and passed exact-head CI on `79fb9a42`. Corpus provenance and independent expected-result review remain incomplete. See [M10 validation report](m10-validation-report.md) for the current evidence record.

This is an evidence-based documentation and source-inspection audit of the branch state available on 2026-12-22. It is not a penetration test, a human independent review, a clean-system binary test, or a fresh CI run against a verified branch-tip SHA. Statuses below distinguish implementation from acceptance evidence.

## Historical implementation update — 2026-12-22

This update supersedes the earlier implementation-state observations below where they conflict. The branch now contains:

- M10-F: bounded 10 MiB file reads; iterative limits of 128 JSON levels, 100,000 nodes, 200,000 links and 10,000 subgraph definitions; a 32-level nested-subgraph ceiling; a cooperative 15-second analyzer deadline; symlink-safe recursive scanning; atomic report output with output-symlink rejection; focused regression tests. See [security review](m10-security-review.md).
- M10-D: pinned PyInstaller 6.22.3 and hooks-contrib 2026.11; separate Windows x86-64 and Ubuntu 22.04/Linux x86-64 builds; binary smoke tests without Python on PATH and in a network-disabled Ubuntu container; license text, CycloneDX SBOM, checksums and build metadata assembly. See [binary distribution record](m10-binary-distribution.md). Build success is not established until both exact-head jobs pass.
- M10-H: packaging workflow push coverage expanded to `feature/**`; Python 3.12 added to test and packaging matrices; synthetic small/medium/large benchmark script and broad large-case budgets added. The benchmark and workflows still require exact-head execution evidence.
- Package version set to 0.2.0 for the candidate.

Remaining evidence gates:
- M10-A: reconcile every accepted v0.1 finding to its source issue/PR evidence and approve final dispositions.
- M10-B: seven synthetic M10 fixtures and six supplementary externally sourced workflow samples do not establish broad ComfyUI-version compatibility or independently reviewed expected results.
- M10-G: independent human reviewer is still not assigned; no AI review can substitute.
- M10-D/F/H: exact branch-tip tests, packaging, binary jobs and benchmark artifacts must pass. The CI definitions themselves are not proof of success.
- Owner acceptance and release authorization remain separate.

## 1. Historical executive assessment — 2026-12-22

M10 implementation has started. The branch contains parser/CLI/report changes, UI-format fixtures, v0.1 JSON golden fixtures, and related documentation. Earlier statements that M10 implementation had not started are stale.

The current implementation status is:

- **M10-B:** format detection and seven synthetic saved-UI fixture cases are present. This is limited synthetic structural coverage, not broad ComfyUI-version compatibility evidence.
- **M10-C:** API prompt analysis is explicitly deferred to the v0.3 backlog. Credible API-prompt-shaped input is heuristically classified and rejected as unsupported; no API analysis is a v0.2 requirement or claim.
- **M10-D:** pinned PyInstaller standalone build pipelines and license/SBOM/checksum/provenance assembly are implemented for Windows x86-64 and Ubuntu 22.04/Linux x86-64. Exact-head builds and artifact inspection are pending.
- **M10-E:** an additive `format` report field and v0.1 golden-report comparisons are implemented. Exact-head CI evidence is pending.
- **M10-F:** bounded reads, structural resource ceilings, cooperative per-workflow and batch deadlines, batch file/directory/depth caps, symlink-safe scans and atomic report output are implemented with focused tests. Exact-head CI and independent review are pending.
- **M10-H:** Python 3.10/3.12/3.14 test and packaging matrices, feature-branch packaging triggers and synthetic performance benchmarks are implemented. Exact-head results and artifact inspection are pending.

M10-A final owner disposition review, M10-G independent human review, and M10-J owner acceptance remain open. M10-B evidence remains limited; no broad ComfyUI-version or accuracy claim is made.

## 2. Acceptance matrix at original audit — 2026-12-22

| Work package / gate | Acceptance requirement | Evidence observed | Status |
|---|---|---|---|
| M10-A (P0) | Every accepted v0.1 finding fixed, tested, or explicitly deferred with rationale | All 13 classifications and dispositions approved by the repository owner on 2026-12-24; F-008 remains open only under the separate M10-G human-review gate | **APPROVED — OWNER DISPOSITION COMPLETE** |
| M10-B (P0) | Supported saved-UI structures documented and covered by regression tests; no universal-version claim | Seven synthetic UI fixtures plus nine mixed-origin supplementary samples; object-form subgraph links corrected and exact-head push/PR CI-verified on `e9922254`; provenance and independent expected-result review remain pending | **IMPLEMENTED — LIMITED EVIDENCE** |
| M10-C (conditional P1) | Complete feasibility decision and preserve safe unsupported-input handling; no API implementation required in v0.2 | Feasibility record documents separate data model and validation requirements; API-shaped JSON is heuristically classified and rejected, not analyzed | **COMPLETE — DEFERRED TO v0.3 BACKLOG** |
| M10-D (P0) | Standalone Windows and Linux binaries; clean supported systems; offline execution; licences, notices, SBOM, checksums and provenance | Both standalone targets and the expanded CLI contract smoke test passed on exact head `e9922254`; both bundles, SBOMs, notices, performance records and every listed checksum were manually inspected | **IMPLEMENTED — TECHNICAL GATES PASSED** |
| M10-E (P0) | Preserve v0.1 JSON fields/types/meanings and diagnostic IDs; golden compatibility tests | Six v0.1 expected-report fixtures and CLI comparisons are present; `format` is additive; exact-head tests and packaging passed on `e9922254` in both push and PR workflows | **IMPLEMENTED — CI PASSED** |
| M10-F (P0) | Measured byte, JSON nesting, node, link, subgraph-depth and resource limits; adversarial tests; offline/read-only/privacy and filesystem/output-path safety evidence | Actual bounded 10 MiB read; structural ceilings; cooperative analyzer deadline; symlink-safe scans; atomic report output; focused tests. Exact-head push and PR CI passed on `e9922254`; independent human review remains pending | **IMPLEMENTED — CI PASSED; HUMAN REVIEW PENDING** |
| M10-G (P1) | Independent human review of the maintainer-authored synthetic corpus, expected results and implementation; external real-world checks are supplementary only | Synthetic regression corpus and M10 fixtures exist; no independent human reviewer has reviewed/labelled the expected results. Nine mixed-origin external samples remain local supplementary observations and are excluded from public distribution and accuracy metrics | **OPEN — HUMAN REVIEW REQUIRED** |
| M10-H (P1) | Supported CI/build matrix, performance evidence and release materials | Test/packaging matrices and standalone targets passed on `e9922254` in push and PR workflows; six benchmark artifacts were uploaded and a representative artifact inspected. Synthetic performance evidence is bounded and clearly qualified; no supplementary third-party workflow is redistributed | **IMPLEMENTED — CI/PERFORMANCE EVIDENCE RECORDED; SCOPE LIMITED** |
| M10-I (P1) | Release notes, support matrix, known limitations, rollback/recovery, release checklist and exact evidence records | Release records, exact-head push/PR CI URLs, bundle contents, checksums, SBOM and performance evidence are recorded. Independent reviewer sign-off and owner acceptance remain pending | **PARTIAL — REVIEW / OWNER APPROVAL PENDING** |
| M10-J (P1) | Owner reviews complete evidence and explicitly accepts PR/release gates | Draft PR #10 exists; owner acceptance and separate merge/release approvals have not been recorded | **OPEN — OWNER REVIEW REQUIRED** |
| Owner/release gate | Final evidence review and explicit owner approval | No M10 acceptance approval; no merge/release authorization | **NOT APPROVED** |

## 3. Detailed findings

### 3.1 M10-A — corrective traceability

The existing register contains 13 entries, but it is not yet a complete acceptance record.

The 13-entry register has been refreshed against the current implementation. F-003/F-004/F-005/F-007/F-011 now distinguish implemented controls from exact-head verification; F-001/F-002/F-006 remain explicit v0.3 deferrals; F-009/F-010 remain by-design findings; F-012 is implemented; F-013 remains the approved source-only v0.1 release decision.

M10-A source mapping to the available merged PR history is complete; no standalone issue records were found. M10-A remains partial until the repository owner reviews and approves the final disposition of all 13 entries. No unresolved v0.1 issue is silently reclassified as a v0.3 feature.

### 3.2 M10-B — ComfyUI saved UI format compatibility

The parser recognizes a saved UI workflow by a top-level `nodes` array, tolerates unknown fields, defaults absent/null links to an empty array, and reports selected malformed structures through the engine. Seven synthetic fixtures remain the deterministic regression basis. A mixed-origin supplementary set of nine workflow samples exposed object-form links inside subgraph definitions; the implementation normalizes that representation for validation and retains array-only root-graph handling. The correction was committed and exact-head push/PR CI-verified on `e9922254`.

This remains limited evidence, not the full acceptance claim of broad ComfyUI compatibility. The nine owner-supplied files are supplementary exploratory evidence only: their upstream provenance, export versions, redistribution permissions and independent expected-result labels are not recorded. The six externally sourced samples remain supplementary visual-open evidence only. Neither corpus proves broad analyzer accuracy, semantic correctness or runtime execution.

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

- The M9/M10 maintainer-authored synthetic corpus is the deterministic regression and expected-result basis; it is not an independent oracle until reviewed.
- External workflow checks are supplementary local observations only; raw third-party workflow files, model assets and identifying details are not included in NodeMedic. Owner-confirmed visual-open results do not establish semantic or runtime correctness.
- An independent human reviewer remains unassigned/unrecorded; M10-G cannot be signed off until a qualified reviewer independently reviews the synthetic expected results and implementation and dispositions findings.
- A synthetic benchmark with explicit 100/5,000/20,000-node cases and 15-second/128-MiB large-case budgets is implemented. CI must produce artifacts on the exact head; real-export timings remain desirable additional evidence.
- Test and packaging workflows cover Python 3.10/3.12/3.14, and packaging push triggers include `feature/**`. Exact-head push and PR workflows passed all matrix jobs on `e9922254`; six benchmark artifacts were uploaded and a representative artifact was inspected.

## 3.8 M10-I/J — release hardening and owner review

The [release hardening checklist](m10-release-checklist.md), [candidate support matrix](m10-support-matrix.md), [draft release notes](release-notes-v0.2.0-draft.md) and [validation report](m10-validation-report.md) contain the exact-head workflow URLs, binary performance values, bundle/SBOM/checksum inspection and known limitations. Independent human reviewer sign-off and final owner dispositions remain open before M10-I/J can close. No merge, tag, release publication or asset upload is authorised by this PR.

## 3.9 Explicit v0.3 deferred backlog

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

M10-D/F implementation, exact-head CI and binary artifact verification are technically complete. M10-A source mapping is complete; final owner disposition remains open. M10-E exact-head compatibility CI passed. M10-G remains open pending an independent human reviewer. M10-H synthetic benchmark evidence and matrix CI are recorded; supplementary third-party workflow evidence is not cleared for redistribution. M10-I release evidence and documentation are present, but independent reviewer sign-off remains open. M10-J requires explicit owner acceptance. M10-C is acceptably deferred.

No application code or CI workflow is changed by this audit document. The packaging-trigger issue is recorded for implementation, not silently changed as part of this documentation correction.

## 6. Required next actions

1. Verify exact-head tests, packaging validation and both standalone binary jobs; inspect SBOM, notices, checksums and offline smoke-test artifacts.
2. Obtain owner review and approval of the 13 M10-A classifications and final dispositions.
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
- **Standalone evidence:** Both platform build jobs completed SBOM schema validation, checksum verification, and their platform-specific smoke test. Build artifacts were downloaded and manually inspected; bundle contents, performance values and all listed checksums were verified. Independent human implementation review remains a separate M10-G gate.
- **Workflow warnings:** GitHub reported Node.js 20 deprecation annotations for the pinned setup-python and upload-artifact actions, which were forced onto Node.js 24 by the runner. These warnings did not fail the workflows and should be addressed in a future workflow-maintenance change.

### Updated acceptance interpretation

M10-B's object-form subgraph-link correction is now committed, pushed and exact-head CI-verified. This closes the specific code/CI verification gap for that correction; it does **not** establish broad ComfyUI-version compatibility, independent expected-result accuracy, semantic correctness, or runtime compatibility.

The nine mixed-origin workflow samples remain supplementary exploratory evidence. The generic handling and provenance limitations are recorded in [docs/m10-workflow-provenance.md](m10-workflow-provenance.md); no per-file identity or permission register is published. Original source and author, backend ComfyUI release, redistribution permission and complete sanitisation remain unverified. M10-G therefore remains open/evidence-gated.

M10-A final owner disposition, independent human review and explicit M10-J owner acceptance remain open. Exact-head push/PR CI and manual artifact/performance inspection are complete and recorded in the current audit update and validation report. **M10 is not accepted; PR #10 is not approved for merge; no release or asset publication is authorised.**


### 3.8 Supplementary sample provenance and handling — 2026-12-24

The owner confirmed that the supplementary sample set contains both externally sourced material and owner-assembled graphs. Exact upstream identities, authorship, export dates, backend versions and redistribution permissions are not established for every input. Owner assembly of a graph does not establish rights to redistribute its third-party components.

The samples are retained locally for read-only exploratory validation. Their individual workflow, model and custom-node identities are intentionally not enumerated in this repository. No raw third-party workflow or associated model asset is to be added to the repository, fixtures, documentation examples, packages or release assets.

**Acceptance disposition:** M10-G remains open. The sample set is not cleared for redistribution or commercial bundling. Only independently authored examples or examples with documented permission covering all included material may be considered for NodeMedic.

### 3.9 Dependency licensing and example policy — 2026-12-24

A limited review of the supplementary inputs identified unresolved third-party rights and component-provenance questions, including material with non-commercial or attribution/share-alike-style restrictions, asset-specific licence ambiguity, and custom-node dependencies whose exact package revisions were not established.

A limited component-rights review informed this exclusion decision. This public project documentation intentionally does not identify individual workflow, model, checkpoint or custom-node names. Repository-level licences must not be assumed to cover separately distributed weights, derivatives, embedded assets or referenced implementations.

**Acceptance consequence:** the supplementary sample corpus is **not cleared for public redistribution or commercial bundling**. Keep the raw workflows and model assets outside the repository and release assets. M10-G remains open pending independent review and permission-cleared evidence. NodeMedic examples must be independently authored or demonstrably permission-cleared for the intended distribution.


## Current audit update — 2026-12-24

The verified implementation head `e9922254cc52aaa7f891ed5f93cc3f2111761390f8aed8f1ff70f7fecd877620` passed both push- and PR-triggered CI: Tests 6/6, Packaging validation 6/6 and Standalone binaries 2/2 in each event. Both platform bundles were downloaded; required files, CycloneDX 1.6 declarations, performance records and all listed SHA-256 checksums were inspected and verified. Binary performance values and a representative synthetic benchmark artifact are recorded in [the validation report](m10-validation-report.md).

The latest local verification on that implementation head passed 176 tests, documentation checks for 21 Markdown files, compileall and `git diff --check`. This audit then identified and corrected additional documentation issues: stale exact-head/CI status wording, remaining identifying labels for supplementary third-party workflows, literal escaped newline characters in the release checklist, and an omitted PyInstaller one-file temporary-directory/noexec limitation. The generated standalone README now carries that operational caveat. The standalone CI was also extended to exercise restricted child PATH, Unicode/spaced absolute and relative paths, JSON output, input/output alias rejection, read-only input, exit codes 1/3 and a large input. The expanded standalone CLI contract test, generated-bundle README notice and documentation corrections passed exact-head push and PR workflows on `e9922254`. Both platform bundles were downloaded; bundle contents, CycloneDX 1.6 SBOMs, licence notices, performance records and every listed SHA-256 checksum were inspected. Linux was built and smoke-tested on the declared Ubuntu 22.04/glibc 2.35 baseline; Windows x86-64 was built and smoke-tested on Windows Server 2022. The standalone workflow also verified Linux execution in a network-disabled container and Windows execution without Python on PATH.

**Current gate decision:** M10-D/F implementation, expanded CLI smoke tests, exact-head CI and bundle inspection are technically complete. M10-A source mapping to merged PR history is complete; final owner disposition remains open. M10-G remains open because no independent human reviewer has completed expected-result and implementation review. M10-J remains open pending explicit owner acceptance. M10 is therefore **not accepted and not ready for merge**. No merge, tag, release publication or release-asset upload is authorised.


### 3.11 Post-external-audit code and build-pipeline hardening — 2026-12-24

A read-only audit of branch head 99dc986 identified a controlled-input crash, two parser accounting bypasses, non-standard JSON acceptance, an NM305 consistency gap, duplicate-definition validation loss, UUID normalization and sibling-scope gaps, terminal control-character injection, a CLI report-output inconsistency, a standalone measurement deadlock/PID-query weakness, mutable schema/container references, duplicated package-version literals, and stale documentation.

The candidate now contains regression-backed corrections for those issues. In particular, the parser enforces a consistent 4,300-digit integer-token cap across supported Python versions, converts JSON decoder ValueError exceptions into controlled input failures, and counts subgraph lists in entry/depth budgets; the graph engine normalizes UUIDs, validates duplicate definition objects, resolves sibling definitions from the complete parent scope and reports conflicting single-input links; terminal text is escaped; and missing-directory JSON reports honour --output. The standalone measurement harness no longer uses an undrained stderr pipe and retains a Windows process query handle before waiting. CI now pins the CycloneDX 1.6.1 schema by SHA-256 and the Ubuntu 22.04 container by image digest; version metadata is derived from the installed package.

The audit also corrected the findings classification table (13 entries now sum to 13), stale JSON-format/version/test-count documentation, the PLAN closing status, the misleading warning-only golden fixture name, and the documentation link check's treatment of inline code.

Local verification: Initial local run: 192 tests passed before the final integer-boundary regression; the final exact-head CI ran 193 tests successfully, and 21 Markdown checks passed, compileall passed, the synthetic benchmark met its configured budgets, and git diff --check passed. Fresh exact-head push/PR CI for the hardening candidate is still required.

The sibling-definition behavior was not treated as an unsupported guess: current ComfyUI traversal registers definitions before validating graph nodes, and the upstream frontend issue record documents and closes a sibling-definition ordering bug. The NodeMedic regression now verifies a nested definition can resolve a sibling in its parent definition list.

**Gate status remains unchanged:** M10-A owner disposition, M10-G independent human review and M10-J owner acceptance are open. This update does not mark M10 complete or make PR #10 merge-ready.


### 3.12 Final post-audit exact-head CI and standalone bundle inspection — 2026-12-24

Verified candidate head: a581f6998cad3e821194f72b5206345635cea861f0ec1a244c09e1c08aebe7a1.

- Push Tests: run 51628701179, 6/6 jobs passed; logs confirm 193 tests passed.
- Push Packaging validation: run 51628701150, 6/6 jobs passed.
- Push Standalone binaries: run 51628701054, 2/2 jobs passed.
- PR Tests: run 51628709413, 6/6 jobs passed.
- PR Packaging validation: run 51628709405, 6/6 jobs passed.
- PR Standalone binaries: run 51628709402, 2/2 jobs passed.

The Windows x86-64 and Linux x86-64/glibc 2.35 push artifacts were downloaded and inspected. All eight manifest-listed hashes matched in both bundles. Each bundle contains the application executable, NodeMedic licence, Python and PyInstaller notices, CycloneDX 1.6 SBOM, provenance, performance record and README. Both SBOMs contain Python and the PyInstaller bootloader and were validated against the pinned CycloneDX 1.6.1 schema. BUILD-INFO records the exact candidate head, Python 3.14.11 and PyInstaller 6.22.3. The extended standalone CLI contract passed on both platforms.

**Technical CI and artifact gates are complete for this candidate.** This does not satisfy M10-G: the required independent blind review of the synthetic expected-result corpus remains outstanding. M10-A final owner disposition and M10-J explicit owner acceptance also remain open. PR #10 must remain draft/unmerged until those gates close.


## Current follow-up audit update — 2026-12-24

A post-a581f699 source audit found additional edge cases in parser resource accounting, batch report-output safety, standalone bundle manifest validation and standalone build-directory handling. The corrections and regression coverage are recorded in [M10 findings traceability](m10-findings-traceability.md) and [M10 validation report](m10-validation-report.md).

The confirmed parser gap was that malformed non-array values under a `subgraphs` key were excluded from the generic iterator and therefore escaped nested depth/entry accounting. The scanner gap was that an existing report-output path could be replaced after incomplete enumeration even though an undiscovered input or hard-link alias could not be excluded. Both have code corrections and targeted regression tests. Standalone smoke validation now requires the executable and documented bundle contents, rejects unsafe Windows path forms in the checksum manifest, and checks exact manifest coverage and hashes; bundle assembly also rejects a symlinked `dist` parent. A duplicate `scan_errors` contract row was removed.

These follow-up changes post-date the previously recorded a581f699 exact-head CI and bundle inspection. They were subsequently verified on source head `098c2708432bc90ab457c5e5140b07212e0989cd0b85e723526429f0e173d94e`: push and PR Tests passed 6/6 each (204 tests), Packaging validation passed 6/6 each, and Standalone binaries passed 2/2 each. Run IDs, artifact archive digests and verification boundaries are recorded in [the validation report](m10-validation-report.md). Historical audit sections above remain historical records and are not rewritten as if they covered these later changes.

**Gate status:** M10-A owner disposition, M10-G independent human review and M10-J explicit owner acceptance remain open. PR #10 must remain draft and unmerged; no tag, release publication or release-asset upload is authorised.


## 14. Owner M10-A disposition approval — 2026-12-24

The repository owner approved all 13 proposed M10-A finding classifications and dispositions in full, including the limitations stated in the findings-traceability register. The authoritative item-by-item approval record is in [M10 findings traceability](m10-findings-traceability.md#owner-disposition-approval--2026-12-24).

This update supersedes earlier statements in this audit that M10-A owner disposition was pending.

| Gate | Current status | Meaning |
|---|---|---|
| **M10-A** | **APPROVED / CLOSED** | All 13 original finding classifications and dispositions have explicit owner approval. |
| **M10-G** | **OPEN** | F-008 remains open pending independent human blind review of the synthetic corpus, expected results and implementation, with findings dispositioned. AI-assisted review does not satisfy this gate. |
| **M10-J** | **OPEN** | The owner has not given explicit overall M10 acceptance. M10-A approval is not M10-J acceptance. |
| **Merge / release** | **NOT AUTHORIZED** | PR #10 remains draft and unmerged. No merge, tag, release publication or release-asset upload is authorized. |

The approval changes only the M10-A owner-disposition state. It does not close M10-G or M10-J, expand the accepted v0.2 scope, remove any documented limitation, or authorize distribution of supplementary third-party workflow/model material.


## 15. Owner M10-G disposition — 2026-12-24

**Decision:** The repository owner accepts the existing maintainer-authored synthetic regression corpus, automated test evidence and supplementary validation as sufficient for the intended v0.2 scope, and waives the requirement to obtain an independent human review for this candidate. No suitably qualified independent reviewer is available to the owner.

**Evidence limitation — explicit:** The blind independent assessment was not performed. The expected-result labels remain maintainer-authored and have not been independently verified. This decision is an owner acceptance of that limitation; it is not an independent review, independent validation, or a claim that the corpus is an independent oracle. The scope and limitations already documented for saved-UI format compatibility, static structural analysis, supplementary workflow observations and runtime compatibility remain unchanged.

| Gate | Current status | Meaning |
|---|---|---|
| **M10-A** | **APPROVED / CLOSED** | All 13 original finding classifications and dispositions have explicit owner approval. |
| **M10-G** | **CLOSED BY OWNER WAIVER — LIMITATION ACCEPTED** | Independent human blind review was not performed. The owner accepts the existing v0.2 evidence without claiming independent verification; F-008 remains recorded as an evidence limitation, not as a completed independent review. |
| **M10-J** | **OPEN** | Explicit overall M10 acceptance has not been given. The M10-G waiver is not M10-J acceptance. |
| **Merge / release** | **NOT AUTHORIZED** | PR #10 remains draft and unmerged. No merge, tag, release publication or release-asset upload is authorized. |

This disposition changes only the M10-G acceptance requirement for this v0.2 candidate. It does not expand the supported-format or compatibility claims, remove documented limitations, certify all possible workflow structures, or authorize redistribution of supplementary third-party workflow/model material. Any future claim of independent validation requires a separately completed independent review.