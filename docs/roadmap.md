# NodeMedic — Post-release Roadmap

**Current release:** v0.1.0
**Baseline:** M1-M9 complete; PR #6 and PR #8 merged; the `v0.1.0` tag and published GitHub Release resolve to squash merge commit `b1a036d57fe0aa0774f91a8c84a0d442840521f43196c6687efd3c127bca6980`. M8 merged via PR #8 at `bc57b5b2e011fc6080c0afc66865842458dd520293de171e2d1ff1ce845a0549`.
**Status:** M7, M8 and M9 complete. M10 v0.2 scope is approved and implementation is in progress on `feature/m10-v0.2-planning`; the milestone is not accepted or release-ready. See [docs/m10-plan.md](m10-plan.md) and the [M10 acceptance audit](m10-acceptance-audit.md). Completion of M9 does not authorise publication or release actions.

This roadmap separates documentation close-out, distribution decisions, evidence-based validation, and future product planning. Keep the v0.1.0 implementation scope stable. Requirements in this roadmap are gates, not implied approval to perform the gated work.

## Milestone summary

| Milestone | Name | Intent | Entry status |
|---|---|---|---|
| M7 | Post-release documentation and planning | Correct stale pre-release statements and establish an accurate project record | Approved documentation work on `feature/m7-post-release-roadmap` |
| M8 | Distribution decision and packaging readiness | Select and validate the GitHub-only distribution route | Complete; GitHub-only approved, PyPI deferred; packaging and CI gates passed on PR #8 |
| M9 | Representative workflow validation | Validate a synthetic regression corpus, with external real-world workflows as supplementary evidence | Complete; six synthetic fixtures, supplementary external evidence, audit corrections, and final CI/packaging gates passed; PR #9 squash-merged |
| M10 | v0.2 corrective, compatibility and offline distribution | Correct accepted v0.1 findings, improve saved UI workflow compatibility, and deliver standalone Windows/Linux binaries | Implementation in progress on PR #10; M10-C deferred to v0.3; M10-D/F implemented with exact-head CI pending; M10-A/G evidence gates remain open |

---

## M7 — Post-release documentation and planning

**Goal:** Make repository documentation accurately describe the released v0.1.0 state and record the proposed follow-on work without starting it.

### Scope

- Correct README and PLAN statements that still say PR #6 is awaiting merge or the release is unpublished.
- Record the final merge commit, tag and published release status accurately.
- Add this roadmap with M7-M10 scope, prerequisites, acceptance criteria and gates.
- Check project documentation for contradictory release-state statements and obsolete release instructions.
- Preserve the v0.1.0 technical scope; do not modify application code or release artifacts.

### Requirements before work

- Confirm the current `main` branch, final merge commit, `v0.1.0` tag target and GitHub Release state.
- Work on a dedicated M7 branch created from the verified `main` head.
- Inspect all documentation that makes release-status claims before editing.
- Do not rewrite technical history or alter release tags/assets.

### Documentation quality gates

- Validate internal Markdown links, including repository-relative links and fragment anchors where the chosen checker supports them.
- Check Markdown syntax/style with a documented, repeatable lint command or an explicitly recorded manual review if no linter is adopted.
- Check consistency of version, tag, merge commit, release status, supported Python versions, input-format boundaries and diagnostic-code references across README, PLAN, architecture, diagnostics and roadmap documentation.
- Search for obsolete pre-release wording and ensure no contradictory milestone status remains.
- Review the documentation-only diff for accidental application-code, test, workflow or release-artifact changes.
- Record the exact validation commands/tools and their outcomes in the PR description or milestone completion record. A check that was not run must not be reported as passing.

### Acceptance criteria

- README identifies v0.1.0 as published and links to this roadmap.
- PLAN records M1-M6 and release publication as complete, with correct commit identity.
- No remaining documentation claims PR #6 is pending or v0.1.0 is unpublished.
- M8-M10 are described as proposed, not active or approved implementation.
- Internal Markdown links and fragment anchors resolve, or any known checker limitation is explicitly recorded.
- Markdown lint or the documented manual style review passes.
- Version/release facts, supported formats, platform/Python support and diagnostic references are consistent across the reviewed documentation.
- Documentation diff is reviewed; application code, tests, tag and release assets remain unchanged.

### Completion gate

M7 is complete when the documentation checks pass and the documentation-only changes are reviewed and merged through the repository's normal PR process. M7 does not authorise starting M8.

---

## M8 — Distribution decision and packaging readiness

**Goal:** Decide whether NodeMedic should be distributed through PyPI, GitHub-only source/releases, or another channel, and prepare the selected route only after approval. The repository owner approved GitHub-only distribution for v0.1.0 on 2026-12-20; PyPI is deferred until substantial demonstrated need.

### Scope to evaluate

- PyPI package-name availability and naming suitability.
- Package metadata, version consistency, README rendering, license inclusion and source distribution contents.
- Wheel and sdist reproducibility and clean-environment installation.
- Supported Python versions and operating systems.
- Trusted Publishing/OIDC, release provenance and credential handling if PyPI is selected.
- Release process, rollback/yank strategy, ownership and long-term maintenance implications.
- Whether the expected user benefit justifies the additional publication and support burden.

### Requirements before work

- M7 documentation close-out is merged.
- A written distribution decision compares at least GitHub-only distribution and PyPI; other channels may be considered if justified.
- Confirm the package name is available and appropriate at the time of the decision; do not assume availability.
- Define who controls the publishing identity, account recovery path and maintainer succession without recording credentials in the repository.
- Obtain explicit approval for the chosen channel and the exact publication actions.
- Build and inspect artifacts locally/CI first; no public package upload during evaluation.
- Define the supported Python/OS matrix and the versioning policy before treating artifacts as release candidates.

### Packaging and supply-chain validation gates

1. Build wheel and sdist from a clean checkout using an isolated build environment; record toolchain versions and build commands.
2. Inspect both artifacts' file lists and metadata. Confirm package contents, entry points, license, README/metadata rendering, version and Python requirement; exclude tests, local data, credentials and unrelated files unless deliberately included.
3. Run `twine check dist/*` (or an equivalent documented metadata/rendering check) before any index upload.
4. Install the built artifacts into clean isolated environments on the supported Python/platform matrix; run `nodemedic --version` and representative CLI smoke tests.
5. Verify artifact hashes and retain the exact tested artifacts so the uploaded files are the ones that passed validation.
6. Prefer GitHub Actions Trusted Publishing with OIDC for PyPI when supported; avoid long-lived publishing tokens. Restrict publishing permissions to the release job and intended protected release event.
7. Define provenance/attestation expectations, workflow permission boundaries, dependency/toolchain pinning policy, and the process for reviewing changes to the publishing workflow.
8. Define version immutability, correction/yank policy, release ownership, account recovery and post-publication verification.
9. If using TestPyPI, treat it as a staging test only; verify install and CLI behavior from the staged artifact before any production publication.
10. After any separately authorised publication, independently verify project metadata, uploaded artifact names/hashes, installability and release references.

### Acceptance criteria

- A decision record documents options, trade-offs, selected channel and rationale.
- Package metadata and version are consistent across project files and built artifacts.
- Clean builds produce valid wheel and sdist artifacts.
- Artifact contents, metadata, README rendering and license inclusion are checked.
- `twine check` or an equivalent documented check passes.
- Clean artifact installation and CLI smoke tests pass in isolated environments on the supported Python/platform matrix.
- Tested artifact hashes are recorded and match the artifacts selected for publication.
- Publishing uses a documented, least-privilege, recoverable process with provenance/integrity controls appropriate to the selected channel.
- If PyPI is rejected, the reason and supported GitHub distribution workflow are documented.

### Completion gate

M8 closes with an approved distribution decision and verified packaging procedure. Actual publication to PyPI or another package index is a separate action requiring explicit authorisation; it must not be inferred from completion of the evaluation. A publication must use the exact validated artifacts and be followed by independent verification.

---

## M9 — Representative workflow validation

**Status:** Complete. Six maintainer-authored synthetic fixtures form the committed regression corpus. External real-world Comfyroll validation (source commit `d08ac834df18f1348a29539d196d7b9b67bc2138`, retrieved 2026-12-21T07:09:15+02:00) is supplementary evidence only, not a committed regression corpus. The AI-assisted read-only audit was completed; its three P2 recommendations were implemented and verified. No analyzer source changes.

**Goal:** Establish how well the v0.1 static analyzer behaves on a committed synthetic regression corpus and on representative external ComfyUI UI workflow files as supplementary evidence.

### Scope (approved)

- Committed regression corpus: six synthetic, maintainer-authored saved ComfyUI UI-format workflow fixtures (m9-01, m9-02, m9-03, m9-05, m9-06, m9-07) across five categories.
- Maintainer-authored expected baselines in `tests/expected-results-m9.json`; tests compare actual results against explicit baselines.
- A baseline `matches` result is not proof of diagnostic accuracy.
- Supplementary external validation: six Comfyroll workflow templates downloaded from `https://github.com/Suzie1/Comfyroll-Workflow-Templates` at commit `d08ac834df18f1348a29539d196d7b9b67bc2138` (branch `main`, retrieved 2026-12-21T07:09:15+02:00). All six were valid saved UI-format JSON workflows; no parser failures or crashes; four clean; two Modular workflows produced three NM302 missing-endpoint findings each; ~0.20s per workflow. Direct inspection found the same two stale/orphaned serialized link records in both Modular files (link 578: missing source node 39; link 1839: missing source and target nodes 615 and 631). The owner separately confirmed all six open with expected layout/grouping and no visual errors. Retain the findings as serialized-structure diagnostics; visual-open success is not evidence of execution or semantic correctness. External contents remain outside the repository.
- Redistribution of external workflows is not an M9 completion requirement. Publicly accessible external workflows may serve as test inputs, but redistribution permission is not claimed and their contents must not be added to the repository.
- The analyzer implementation is frozen for M9. No files under `src/nodemedic/` are modified.

### Requirements before work

- M7 is complete.
- Each committed fixture is synthetic and maintainer-authored, with documented provenance in `MANIFEST.md`. No external workflow content is committed.
- Confirm fixtures are saved UI workflow JSON, not API prompt JSON.
- Establish expected-result baselines before using corpus results to change analyzer behaviour.
- Do not execute workflows, import custom-node code, load models or access remote services as part of static validation.
- Define corpus inclusion, exclusion, retention and removal procedures before collecting files.
- External Comfyroll validation uses publicly accessible templates as supplementary evidence only; no redistribution claim is made and their contents must not be committed.

### Corpus coverage and review method

- Maintain a corpus manifest for every committed fixture: stable fixture ID, source/provenance, permission or licence basis, original format/version when known, sanitisation status, expected-result review status and associated regression test.
- The six committed synthetic fixtures cover: minimal/clean graphs (m9-01, m9-07), a warning-only inconsistent link (m9-02), a structural missing-node error (m9-03), a nested-subgraph with boundary definitions (m9-05), and a large synthetic stress fixture with branching (m9-06).
- External Comfyroll validation provides additional coverage beyond the committed corpus: real-world templates with custom-node types, reroutes, notes, large graphs and model/conditioning/latent/VAE connections.
- Set an explicit minimum corpus size (six committed fixtures across five categories) before collection begins.
- External validation has no independent ground-truth oracle. For the two Modular files, direct JSON inspection confirms the referenced endpoints are absent from the serialized graph, but cannot establish author intent or classify the analyzer result as a false positive/negative. The owner-observed visual-open success is a separate check and does not negate the serialized inconsistency.
- Record analyzer/runtime versions, command-line options, platform and Python version for each run.
- Define representative large-file/large-graph performance cases and record file size, node/link counts and elapsed time. No predeclared performance threshold is approved.
- Treat the corpus as a regression set, not a complete specification of all ComfyUI workflow variants.

### Acceptance criteria

- Committed corpus: six synthetic maintainer-authored fixtures across five categories, with manifest provenance and maintainer-authored expected results.
- Expected results are maintainer-authored baselines; a `matches` disposition is not an independent accuracy assessment.
- Regression tests link each admitted fixture to its expected results.
- False positives, false negatives, indeterminate outcomes and unsupported cases are recorded and dispositioned.
- Performance observations are recorded; no predeclared threshold is claimed.
- External Comfyroll validation is recorded as supplementary evidence with source provenance and retrieval metadata.
- Existing unit tests and cross-platform CI remain green.
- No sensitive or unlicensed external workflow data is committed.
- Claims remain bounded: static validation does not establish runtime executability, custom-node installation, model availability or semantic correctness.
- The AI-assisted read-only audit was completed; its three P2 recommendations were implemented and the corrected head passed CI. This is not human independent review or proof of analyzer accuracy.
- The repository owner approved M9 completion after the final verification gates passed.

### Completion gate

M9 is complete: the synthetic corpus and expected results are approved, external validation evidence is recorded as supplementary only, regression tests pass, CI and packaging checks are green on the final commit, and the repository owner approved milestone completion. Any feature expansion discovered during validation remains separately scoped and approved; it does not silently enter M9.

---

## v0.3 — Deferred feature backlog (not yet approved for implementation)

The following capabilities have been explicitly kept out of v0.2 and recorded as candidates for a separately scoped v0.3 release. This is a planning backlog, not a commitment that every item will ship:

- API prompt JSON analysis and validation; v0.2 retains heuristic format classification and controlled rejection only.
- NM501 missing/incomplete workflow metadata diagnostics.
- macOS standalone binaries and macOS support.
- Opt-in installed-environment/custom-node inventory over directories explicitly selected by the user.
- External metadata services and remote compatibility databases.
- Dependency installation, custom-node installation/update, environment remediation and broad workflow portability management.
- Model/checkpoint dependency extraction and model path/portability checks.
- Automatic workflow repair or modification.
- Workflow runtime execution, dynamic validation and custom-node execution/testing.
- Bundling ComfyUI, models, checkpoints, custom nodes or their dependencies.
- Telemetry, hosted analysis, workflow uploads or remote processing.
- PyPI publication; GitHub Releases remain the approved distribution channel unless a later review and explicit approval changes the decision.

Each candidate needs its own v0.3 scope, design, acceptance criteria and owner approval. Security, privacy, licensing and supportability reviews are required where applicable. None of these items is part of M10 acceptance.

## M10 — v0.2 corrective, compatibility and offline distribution

**Status as of 2026-12-22:** Implementation is underway; acceptance remains evidence-gated. M10-B has seven synthetic compatibility fixtures plus supplementary Comfyroll visual-open evidence; broad version compatibility and independent expected-result review remain open. M10-C is complete as a v0.3 deferral. M10-D now has a pinned PyInstaller build, Windows/Linux offline smoke-test workflow, licence/notice/SBOM/checksum assembly, and build instructions; both platform jobs must pass on the exact PR head. M10-E has v0.1 golden compatibility tests; exact-head CI remains pending. M10-F now enforces bounded reads, JSON/graph/subgraph ceilings, a cooperative analysis deadline, symlink-safe scanning and atomic report output; exact-head CI remains pending. M10-A source-evidence reconciliation, M10-G independent human review, and M10-H measured benchmark/CI evidence remain open. See [acceptance audit](m10-acceptance-audit.md), [binary distribution record](m10-binary-distribution.md), and [security review](m10-security-review.md).

**Goal:** Deliver a corrective v0.2 release that resolves accepted v0.1 findings, improves compatibility with ComfyUI workflow formats, and provides practical standalone offline installation through Windows and Linux binaries.

**Approved product direction:** The three defining outcomes are more reliable analysis, better saved UI workflow compatibility, and easier offline deployment. Saved UI workflow JSON remains the supported input format for v0.2. API prompt JSON analysis is deferred to the v0.3 backlog; the current parser only heuristically classifies and rejects API-shaped input.

### Scope

- Audit and correct accepted v0.1 findings with traceable regression tests.
- Improve support for ComfyUI saved UI workflow JSON variations and schema evolution.
- Preserve API-prompt detection and controlled rejection; API prompt analysis is deferred to v0.3 and is not a v0.2 deliverable.
- Preserve the v0.1 JSON report contract throughout v0.2 wherever practical; keep diagnostic IDs and meanings stable.
- Build standalone Windows and Linux binaries containing the Python runtime and minimum NodeMedic runtime dependencies.
- Validate binaries on clean supported systems without Python or runtime dependency downloads.
- Strengthen parser resilience, resource limits, security/privacy and independent validation.
- Keep ordinary analysis local, offline and read-only.

### Explicit non-goals

- Bundling ComfyUI, models, custom nodes or unrelated third-party software.
- Workflow execution, custom-node import/execution, automatic repair or installation.
- Model downloads, external metadata services, remote compatibility databases or mandatory network access.
- Telemetry, hosted analysis or workflow uploads.
- Installed-environment inventory, custom-node inventory and unrestricted filesystem discovery; all are deferred to the v0.3 backlog.
- Broad workflow portability/dependency management or environment remediation.
- macOS binaries unless separately justified and approved.
- PyPI publication or changing the approved GitHub-only distribution decision.

### Work packages and priority

| Work package | Priority | Required outcome |
|---|---|---|
| M10-A — v0.1 corrective audit | P0 | Accepted findings fixed, tested or explicitly deferred with rationale |
| M10-B — ComfyUI UI compatibility | P0 | Supported format variations documented and covered by regression tests |
| M10-C — API prompt JSON | P1 / conditional | Complete — feasibility decision recorded; analysis deferred to v0.3 |
| M10-D — standalone binaries | P0 | Windows/Linux binaries run offline on clean systems without Python |
| M10-E — report/diagnostic compatibility | P0 | Existing JSON consumer contract and diagnostic meanings preserved wherever practical |
| M10-F — security, privacy and resilience | P0 | Bounded parsing, adversarial-input tests, offline/read-only guarantees |
| M10-G — independent validation | P1 | Human review and representative, permission-cleared real-world workflow evidence |
| M10-H — CI/performance/release readiness | P1 | Platform build/test automation, performance evidence and complete release materials |
| M10-I — release hardening | P1 | Release notes, support matrix, known limitations, rollback/recovery and final evidence records |
| M10-J — owner review | P1 | Evidence-based owner acceptance and separate merge/release approval |

### Distribution and licensing gates

- Package NodeMedic only: Python runtime plus the minimum required runtime dependencies.
- Do not bundle ComfyUI, models, custom nodes or their dependencies.
- The packaging comparison selects PyInstaller one-file mode over Nuitka and zipapp; see [binary distribution record](m10-binary-distribution.md). Prove the selected approach on both target operating systems.
- Declare CPU architecture and minimum OS/runtime baseline; Linux support must not be described as universal without evidence.
- Test on clean Windows and Linux systems/VMs with no Python, pip or development environment installed.
- Prove that normal analysis works with networking disabled and does not download dependencies.
- Review redistribution rights and obligations for every bundled component. The NodeMedic MIT licence does not automatically grant redistribution rights for third-party components.
- Include licence notices, an SBOM, checksums, source commit/build provenance, build instructions and clean-system validation results.
- GitHub Releases remain the approved distribution channel. Publishing/attaching v0.2 assets requires separate explicit approval.

### Compatibility, evidence and security gates

- Keep UI workflow JSON and API prompt JSON as separate formats with explicit detection/selection and distinct validation rules where required.
- Tolerate unknown/optional fields; malformed or ambiguous input must fail safely rather than be silently accepted.
- Preserve JSON report fields/types/meanings and existing diagnostic-code meanings. Prefer additive changes; document and obtain approval for unavoidable breaking changes.
- Retain the six M9 synthetic fixtures. Add real-world samples only with provenance, redistribution permission/licence, sanitisation and reviewed expected results.
- Require an independent human reviewer before stronger analyzer-accuracy claims. Distinguish format compatibility, static-analysis correctness and runtime compatibility.
- Ordinary analysis must be offline and read-only. No telemetry, external metadata dependency or hidden network call.
- Any future local inventory must require explicit user-selected directories and must not execute custom-node code.
- Enforce 10 MiB input, 128 JSON levels, 100,000 nodes, 200,000 links, 10,000 subgraph definitions, 32 nested subgraph levels and a cooperative 15-second analysis budget; see [security review](m10-security-review.md).
- Run the synthetic 100/5,000/20,000-node benchmark with a 15-second and 128 MiB Python-traced-allocation large-case budget; keep real-export timings separate and evidence-gated.

### Implementation sequence

1. Trace and reproduce accepted v0.1 findings; establish regression baselines.
2. Research and specify ComfyUI saved UI format variations; API prompt feasibility is complete and deferred to v0.3.
3. Freeze report/diagnostic compatibility and input-format contracts.
4. Implement corrective fixes and UI compatibility in small tested slices.
5. Add parser resource limits, adversarial-input tests and offline/privacy verification.
6. Build PyInstaller binaries for Windows/Linux and verify them in clean, offline test environments.
7. Automate reproducible builds, licence/SBOM/provenance generation and clean-system tests.
8. Expand validation corpus and obtain independent human review.
9. Complete platform CI, performance checks, documentation and release checklist.
10. Submit evidence and request explicit owner review. Merge/release actions remain separately gated.

### Acceptance criteria

- Every accepted v0.1 finding is fixed or explicitly deferred with evidence and rationale.
- Supported saved UI workflow variations pass regression tests.
- API prompt JSON is either reliably supported under its own contract or explicitly deferred with a feasibility record.
- Existing JSON report consumers remain compatible, or approved changes have migration notes and compatibility tests.
- Existing diagnostic codes retain their meanings; additions/changes are documented and tested.
- Windows and Linux binaries run on clean supported systems without installed Python or development tools.
- Normal analysis requires no network access or runtime dependency downloads.
- No ComfyUI, models or custom nodes are bundled.
- All bundled components pass licence review; notices, SBOM, checksums and build provenance are included.
- Parser/resource limits and adversarial-input tests pass.
- Independent validation findings are dispositioned and claims are bounded by evidence.
- Performance results, support matrix, installation instructions and known limitations are documented.
- Required CI jobs pass on the final candidate commit.

**Completion gate:** M10 implementation is ready for owner review only when the applicable criteria are evidenced. M10 completion does not authorise merge, tag, publication, binary upload or release announcement. Those actions require separate explicit approval. The complete implementation specification and agent guardrails are maintained in [docs/m10-plan.md](m10-plan.md).

---

## Cross-milestone governance and quality gates

These controls apply to M7-M10 and any follow-on work:

- **Versioning and compatibility:** document supported Python versions, operating systems, input-format assumptions, diagnostic-code stability, JSON report schema compatibility and deprecation policy. Update these records when support changes.
- **Regression control:** every new diagnostic or changed behavior requires focused regression tests, including negative cases and representative fixtures where applicable. Existing CLI exit codes and report contracts must remain compatible unless a versioned change is approved.
- **Security/privacy review:** any new filesystem discovery, environment inventory, network access, remote metadata, telemetry, workflow upload or third-party integration requires a documented threat/privacy review before implementation.
- **Performance:** changes to parsing/traversal/reporting must be evaluated against representative large workflows; record baselines and material regressions.
- **Release/change history:** maintain a user-facing record of behavior changes, compatibility changes, known limitations and release-specific verification.
- **Artifact verification:** any release build must identify the source commit, toolchain, artifact names and hashes, validation results and publication destination.
- **Scope control:** acceptance of a milestone does not approve unrelated features or later milestones. Scope changes require an explicit decision and updated acceptance criteria.
- **Evidence discipline:** distinguish verified behavior from assumptions, inferred metadata and untested claims. Record checks not run as not run, not passed.

## Global constraints for M7-M10

- Keep NodeMedic local-first, offline and read-only.
- Do not execute workflows or import/execute custom-node code.
- Do not automatically install nodes, download models or repair workflows.
- Do not claim model/node availability unless verified against explicit environment data.
- Do not add telemetry, hosted analysis or remote workflow uploads without a separate privacy/security review and approval.
- Preserve existing diagnostic and report contracts unless a versioned change is designed and tested.
- Do not publish packages, create releases, or make irreversible repository changes without explicit authorisation.

## Current execution boundary

M7 and M8 are complete. M8 implementation and verification are recorded in merged PR #8 (squash merge `bc57b5b2e011fc6080c0afc66865842458dd520293de171e2d1ff1ce845a0549`). M8 completion does not authorize attaching binary assets to v0.1.0 or publishing to PyPI. M9 is complete. M10 planning documentation is underway on `feature/m10-v0.2-planning`; implementation requires separate explicit approval.
