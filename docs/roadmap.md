# NodeMedic — Post-release Roadmap

**Current release:** v0.1.0
**Baseline:** M1-M9 complete; PR #6 and PR #8 merged; the `v0.1.0` tag and published GitHub Release resolve to squash merge commit `b1a036d57fe0aa0774f91a8c84a0d442840521f43196c6687efd3c127bca6980`. M8 merged via PR #8 at `bc57b5b2e011fc6080c0afc66865842458dd520293de171e2d1ff1ce845a0549`.
**Status:** M7, M8 and M9 complete. M9 closed through PR #9 after the approved AI-assisted audit corrections and successful final test and packaging CI. M10 planning documentation is underway on `feature/m10-v0.2-planning`; implementation remains unauthorised. Completion of M9 does not authorise publication or release actions.

This roadmap separates documentation close-out, distribution decisions, evidence-based validation, and future product planning. Keep the v0.1.0 implementation scope stable. Requirements in this roadmap are gates, not implied approval to perform the gated work.

## Milestone summary

| Milestone | Name | Intent | Entry status |
|---|---|---|---|
| M7 | Post-release documentation and planning | Correct stale pre-release statements and establish an accurate project record | Approved documentation work on `feature/m7-post-release-roadmap` |
| M8 | Distribution decision and packaging readiness | Select and validate the GitHub-only distribution route | Complete; GitHub-only approved, PyPI deferred; packaging and CI gates passed on PR #8 |
| M9 | Representative workflow validation | Validate a synthetic regression corpus, with external real-world workflows as supplementary evidence | Complete; six synthetic fixtures, supplementary external evidence, audit corrections, and final CI/packaging gates passed; PR #9 squash-merged |
| M10 | v0.2 planning | Convert evidence from M8/M9 into a bounded, testable next-release plan | Planning documentation underway; implementation requires separate approval |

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

## M10 — v0.2 planning

**Status:** Planning-only scope documented in [docs/m10-plan.md](m10-plan.md) on `feature/m10-v0.2-planning`. Planning documentation is in progress; no implementation has started or been authorised.

**Goal:** Produce a prioritised, evidence-based v0.2 proposal without beginning implementation.

### Candidate priorities

1. **Model dependency extraction:** identify model references that can be reliably inferred from workflow metadata; distinguish detected references from verified local availability.
2. **Custom-node inventory:** identify node class/type references and map them only to reliable, maintained metadata sources; never execute arbitrary custom-node code.
3. **Portability checks:** flag machine-specific paths, environment assumptions and dependencies that can be established from workflow data.
4. **Potential supporting work:** API prompt JSON analysis, HTML reports, installed-environment comparison, compatibility profiles and CI examples remain candidates, not commitments.

### Requirements before work

- M8 distribution findings and M9 validation findings are available and reviewed.
- Each candidate has a user problem statement, evidence, expected benefit, technical approach and maintenance cost.
- Define data sources, freshness expectations, offline behaviour and confidence levels for model/custom-node detection.
- Define false-positive handling and explicit "unknown/not verifiable" outcomes.
- Preserve local-first, read-only and no-arbitrary-code-execution principles unless a separately reviewed proposal changes them.
- Assess diagnostic-code and JSON-report schema compatibility before proposing breaking changes.
- No candidate is treated as committed scope solely because it appears in this roadmap.

### Feature assessment and design gates

- Score candidate work against documented criteria: user value, evidence of demand, technical feasibility, diagnostic reliability, security/privacy risk, offline compatibility, performance impact, implementation complexity and ongoing maintenance burden.
- Record weights and scoring rationale before ranking candidates; do not present subjective scores as measured facts.
- Map dependencies between candidate features and identify which can be delivered independently.
- For every external or local data source, document provenance, licensing/usage constraints, update cadence, freshness failure behaviour, offline/cache policy and how stale or unavailable data affects confidence.
- Define confidence semantics that distinguish at least: reference detected in workflow data; identifier/name inferred; local presence explicitly verified; compatibility verified. Do not collapse these into a single "available" claim.
- For custom-node identification, define source precedence and ambiguity handling. Class/type names or community metadata are clues, not proof of installed code or runtime compatibility.
- For portability checks, distinguish deterministic findings from warnings that require human verification.
- Define JSON report schema evolution, diagnostic-code stability, exit-code compatibility, deprecation policy and migration requirements before adding or changing externally consumed fields/codes.
- Set measurable performance/resource targets for representative workflows and define how regressions will be detected.
- Perform a security/privacy review for any capability that reads environment inventories, local filesystem state beyond explicit inputs, caches remote metadata or introduces network access.
- Review CI trigger coverage: the packaging workflow currently names main and the historical M8 branch for push events; direct M10 feature-branch pushes are not covered by a general feature-branch pattern. Decide whether to adjust this in a separately approved change.
- Produce a bounded v0.2 scope proposal and explicit go/no-go decision before implementation planning is converted into engineering work.

### Acceptance criteria

- A v0.2 proposal ranks features by user value, reliability, complexity, security/privacy risk and maintenance burden, with scoring rationale.
- Dependencies and sequencing among selected candidates are documented.
- Each selected feature has functional requirements, non-goals, data-source requirements, test strategy and acceptance criteria.
- Data provenance, freshness and confidence semantics are specified for dependency and custom-node detection.
- Backward-compatibility, report-schema and diagnostic-code impacts are documented.
- Security, privacy, offline operation and performance implications are reviewed.
- Explicit go/no-go decision identifies what enters v0.2 and what remains deferred.

### Completion gate

M10 produces an approved v0.2 specification and implementation sequence. Coding, issue creation, milestone creation and release scheduling require separate explicit approval.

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
