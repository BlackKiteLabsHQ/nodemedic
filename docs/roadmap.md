# NodeMedic — Post-release Roadmap

**Current release:** v0.1.0  
**Baseline:** M1-M6 complete; PR #6 merged; the `v0.1.0` tag and published GitHub Release resolve to squash merge commit `b1a036d57fe0aa0774f91a8c84a0d442840521f43196c6687efd3c127bca6980`.  
**Status:** M7-M10 are proposed milestones. Recording them here does not authorise implementation, publication, or release actions.

This roadmap separates documentation close-out, distribution decisions, evidence-based validation, and future product planning. Keep the v0.1.0 implementation scope stable.

## Milestone summary

| Milestone | Name | Intent | Entry status |
|---|---|---|---|
| M7 | Post-release documentation and planning | Correct stale pre-release statements and establish an accurate project record | Approved documentation work on `feature/m7-post-release-roadmap` |
| M8 | Distribution decision and packaging readiness | Decide whether PyPI or another distribution channel is justified | Proposed; requires M7 completion and explicit scope approval |
| M9 | Representative workflow validation | Evaluate the released analyzer against suitably sanitised real-world workflows | Proposed; requires fixture governance and explicit scope approval |
| M10 | v0.2 planning | Convert evidence from M8/M9 into a bounded, testable next-release plan | Proposed; requires M8/M9 findings and explicit planning approval |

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

### Acceptance criteria

- README identifies v0.1.0 as published and links to this roadmap.
- PLAN records M1-M6 and release publication as complete, with correct commit identity.
- No remaining documentation claims PR #6 is pending or v0.1.0 is unpublished.
- M8-M10 are described as proposed, not active or approved implementation.
- Links, Markdown structure and repository-relative paths are valid.
- Documentation diff is reviewed; application code, tests, tag and release assets remain unchanged.

### Completion gate

M7 is complete when the documentation checks pass and the documentation-only changes are reviewed and merged through the repository's normal PR process. M7 does not authorise starting M8.

---

## M8 — Distribution decision and packaging readiness

**Goal:** Decide whether NodeMedic should be distributed through PyPI, GitHub-only source/releases, or another channel, and prepare the selected route only after approval.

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
- A written distribution decision compares at least GitHub-only distribution and PyPI.
- Confirm the package name is available and appropriate at the time of the decision; do not assume availability.
- Define who controls the publishing identity and recovery path without exposing credentials.
- Obtain explicit approval for the chosen channel and the exact publication actions.
- Build and inspect artifacts locally/CI first; no public package upload during evaluation.

### Acceptance criteria

- A decision record documents options, trade-offs, selected channel and rationale.
- Package metadata and version are consistent across project files.
- Clean builds produce valid wheel and sdist artifacts.
- Install and CLI smoke tests pass in isolated environments on the supported Python/platform matrix.
- Artifact contents are checked for secrets, unintended files and license/documentation omissions.
- Publishing uses a documented, least-privilege, recoverable process.
- If PyPI is rejected, the reason and supported GitHub distribution workflow are documented.

### Completion gate

M8 closes with an approved distribution decision and verified packaging procedure. Actual publication to PyPI or another package index is a separate action requiring explicit authorisation; it must not be inferred from completion of the evaluation.

---

## M9 — Representative real-world workflow validation

**Goal:** Establish how well the v0.1 static analyzer behaves on representative ComfyUI UI workflow files beyond synthetic fixtures.

### Scope

- Assemble a small, diverse corpus of saved UI workflow JSON.
- Include workflows with ordinary graphs, nested subgraphs, custom-node references, model/widget metadata, large graphs and version variation where available.
- Compare NodeMedic output with manually reviewed expected structural findings.
- Record unsupported or ambiguous patterns as limitations or candidate issues, not as assumed defects.
- Use findings to identify false positives, false negatives and gaps in diagnostics.

### Requirements before work

- M7 is complete.
- Each workflow has a lawful and documented source/provenance basis and permission or licence suitable for test-fixture use.
- Remove personal paths, usernames, tokens, private URLs, proprietary workflow content and other sensitive data before committing fixtures.
- Confirm fixtures are saved UI workflow JSON, not API prompt JSON.
- Establish a review rubric and expected-result record before using corpus results to change analyzer behaviour.
- Do not execute workflows, import custom-node code, load models or access remote services as part of static validation.

### Acceptance criteria

- Corpus inventory records provenance, format/version notes, sanitisation status and redistribution permission.
- Each fixture has a reviewed expected outcome and rationale.
- Tests cover the supported structural patterns and regression cases discovered.
- False positives, false negatives, unsupported cases and analyzer limitations are documented.
- Existing unit tests and cross-platform CI remain green.
- No sensitive or unlicensed workflow data is committed.
- Claims remain bounded: static validation does not establish runtime executability, custom-node installation, model availability or semantic correctness.

### Completion gate

M9 closes when the corpus is legally and safely usable, expected results are reviewed, regression tests are added, and findings are documented. Any feature expansion discovered during validation must be separately scoped and approved; it does not silently enter M9.

---

## M10 — v0.2 planning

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

### Acceptance criteria

- A v0.2 proposal ranks features by user value, reliability, complexity and maintenance burden.
- Each selected feature has functional requirements, non-goals, test strategy and acceptance criteria.
- Data provenance and confidence semantics are specified for dependency and custom-node detection.
- Backward-compatibility and migration impacts are documented.
- Security, privacy, offline operation and performance implications are reviewed.
- Explicit go/no-go decision identifies what enters v0.2 and what remains deferred.

### Completion gate

M10 produces an approved v0.2 specification and implementation sequence. Coding, issue creation, milestone creation and release scheduling require separate explicit approval.

---

## Global constraints for M7-M10

- Keep NodeMedic local-first, offline and read-only.
- Do not execute workflows or import/execute custom-node code.
- Do not automatically install nodes, download models or repair workflows.
- Do not claim model/node availability unless verified against explicit environment data.
- Do not add telemetry, hosted analysis or remote workflow uploads without a separate privacy/security review and approval.
- Preserve existing diagnostic and report contracts unless a versioned change is designed and tested.
- Do not publish packages, create releases, or make irreversible repository changes without explicit authorisation.

## Current execution boundary

Only M7 documentation close-out is in scope on the M7 branch. M8, M9 and M10 are planning entries with entry gates. Their presence in this document is not approval to begin implementation.
