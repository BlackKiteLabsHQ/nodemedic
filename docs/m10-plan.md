# M10 — v0.2 Planning Proposal

**Milestone:** M10 — v0.2 planning  
**Status:** Proposed planning baseline; no implementation authorised  
**Branch:** feature/m10-v0.2-planning  
**Baseline:** M9 complete; PR #9 squash merge d240541e9078591d53fa9cf6a087ba3e75c1b7080f0ed78d28f59261e9832615  
**Target:** Define a bounded, evidence-based v0.2 specification. This document does not approve feature implementation, issue creation, release scheduling, or publication.

## 1. Purpose and planning boundary

M10 converts the M8 distribution findings and M9 validation evidence into a prioritised v0.2 proposal. Its output is a reviewed specification and implementation sequence, followed by an explicit go/no-go decision.

M10 is planning only. Until a separate implementation approval is given:

- Do not modify application code under src/nodemedic/.
- Do not add or change runtime dependencies.
- Do not implement candidate features or change diagnostic behaviour.
- Do not create implementation issues or a v0.2 release.
- Do not change the v0.1.0 tag, GitHub Release, or distribution decision.
- Preserve the six M9 synthetic fixtures and their expected-result baselines.
- Keep external Comfyroll workflow contents outside the repository.

Documentation corrections and planning records on this branch are permitted.

## 2. Baseline and evidence limitations

### M7–M9 state

- M7 post-release documentation work was merged through PR #7.
- M8 GitHub-only distribution was approved and merged through PR #8. PyPI remains deferred; binary assets for v0.1.0 and package publication require separate authorisation.
- M9 was completed through PR #9. Its six committed fixtures are maintainer-authored synthetic regression inputs. External Comfyroll workflows are supplementary evidence only.
- The M9 AI-assisted read-only audit recommendations were addressed and final pre-merge tests and packaging checks passed. This is not a human independent review.
- M9 did not establish independent false-positive/false-negative rates or broad semantic correctness. Visual opening of the external workflows is not runtime execution or proof of analyzer accuracy.

### Evidence discipline

Every M10 proposal must distinguish:
1. Verified behavior supported by tests or direct inspection.
2. Maintainer-authored expectations and assumptions.
3. Inferences from workflow metadata or external catalogues.
4. Environment facts explicitly inspected on the target machine.
5. Unknown or unverified conditions.

Do not convert an absence of evidence into a claim that a dependency is missing or present.

## 3. Work packages

### M10-A — Baseline and documentation close-out

- Correct stale milestone status statements in README and PLAN.
- Recheck current-main documentation for Markdown syntax, internal links, heading anchors, release facts, supported Python/platform claims, input-format boundaries and diagnostic references.
- Record exact validation tools/commands and outcomes. A check not run must be reported as not run.
- Review M8 packaging and M9 validation findings as inputs to v0.2.
- Inspect the documentation-only diff to ensure application code, tests, workflow definitions and release artifacts are unchanged.

### M10-B — v0.2 product and compatibility specification

Define the intended users, primary problems, product boundaries and measurable outcomes for v0.2.

Resolve:
- Minimum supported Python version versus actively CI-tested versions.
- Supported operating systems versus historically tested environments.
- Saved UI workflow JSON versus API prompt JSON input boundaries.
- Stability guarantees for JSON report fields and diagnostic identifiers.
- Rules for adding, deprecating or changing diagnostic codes.
- Report schema versioning, unknown-field handling and migration expectations.
- CLI and exit-code compatibility policy.
- User-facing change log and release documentation expectations.

The current package minimum is Python 3.10; current CI validates 3.10 and 3.14. Historical local Python 3.12 validation must not be represented as current CI coverage. macOS is not currently in the approved test matrix.

### M10-C — Feature evaluation

Evaluate candidates independently before selecting a coherent v0.2 scope.

| Candidate | Proposed value | Key design question |
|---|---|---|
| Model dependency extraction | Identify model references in workflow data | Which model references are reliably detectable, and what cannot be verified? |
| Custom-node inventory | Identify node class/type dependencies | Which metadata sources are trustworthy, current and maintainable? |
| Portability checks | Identify machine-specific paths and environment assumptions | Which findings are deterministic versus advisory? |
| API prompt JSON | Support an additional ComfyUI representation | Can it be isolated behind an explicit format boundary and parser contract? |
| Installed-environment comparison | Compare workflow references with local environment facts | What filesystem access, consent and privacy boundaries apply? |
| Compatibility profiles | Describe compatibility against known ComfyUI/node versions | What authoritative version data exists and how is staleness represented? |
| HTML reports | Improve report presentation | Is the user value sufficient to justify another output contract? |
| CI examples | Help users automate checks | Which stable CLI/report contract should examples rely on? |

Initial recommendation for evaluation priority:
1. Model dependency extraction.
2. Custom-node identification.
3. Portability checks.
4. API prompt JSON.
5. Installed-environment comparison.
6. Compatibility profiles.
7. HTML reports.
8. CI examples.

This is a proposed evaluation order, not an implementation commitment. Score each candidate against user value, evidence of demand, feasibility, reliability, security/privacy risk, offline compatibility, performance, complexity and maintenance burden. Document weights and rationale before ranking.

### M10-D — Data provenance, freshness and confidence

For each local or external data source, define:
- Source identity, ownership, provenance and usage/licensing constraints.
- Update cadence and maximum acceptable age.
- Offline behavior and whether network access is opt-in.
- Cache location, retention, invalidation and deletion.
- Stale, unavailable, ambiguous and conflicting data behavior.
- Failure handling and user-visible diagnostics.
- Confidence semantics and evidence supporting each state.

At minimum, keep these states distinct:
1. Reference detected in workflow data.
2. Identifier or name inferred from workflow data.
3. Local presence explicitly verified against a user-authorised environment inventory.
4. Compatibility explicitly verified against a defined version/profile.

A detected or inferred reference is not proof of installation, availability or runtime compatibility. Unknown must remain a first-class result.

### M10-E — Security, privacy, offline and performance design

Retain the current local-first, read-only and no-arbitrary-code-execution principles unless a separately reviewed change is approved.

Any feature that reads environment inventories, traverses filesystem locations beyond explicit inputs, caches remote metadata or introduces network access requires a documented threat and privacy review before implementation.

The review must consider:
- Explicit filesystem scope and user consent.
- Symlinks, path traversal, hidden files and sensitive locations.
- Network destinations, opt-in behavior and offline operation.
- Cache contents, permissions, retention and deletion.
- Workflow metadata that may reveal local paths or project details.
- No custom-node import/execution, workflow execution, automatic installation, model download or repair.

Define representative workflow sizes and graph complexity, runtime and memory targets, resource limits, and a repeatable regression-measurement procedure. M9 observations are not an approved performance baseline or threshold.

### M10-F — CI and release readiness

Review the current CI trigger behavior before implementation. The packaging workflow currently names main and the historical M8 feature branch in its push trigger; direct pushes to the M10 branch are not covered by a general feature-branch pattern. Pull requests targeting main are covered by the PR trigger. Decide whether a branch pattern or explicit workflow dispatch is appropriate, without weakening least-privilege permissions.

Also decide:
- Whether Python 3.12 should re-enter the active CI matrix.
- Whether macOS support has sufficient value to justify testing and maintenance.
- Whether a formal JSON Schema should be published for report consumers.
- Whether documentation examples need automated validation.
- Whether repository branch protection and required checks match the intended release process. Verify actual settings rather than assuming they are configured.

No CI workflow change is authorised merely by recording this finding in the plan.

## 4. Proposed M10 sequence

1. Establish the accurate documentation and validation baseline.
2. Agree the v0.2 user problem statement and non-goals.
3. Define support, compatibility and report-schema policies.
4. Score feature candidates and map dependencies.
5. Specify data provenance, freshness and confidence.
6. Complete candidate-specific security, privacy, offline and performance reviews.
7. Produce feature-level requirements, test strategies and acceptance criteria for selected candidates.
8. Publish a bounded v0.2 proposal with deferred items and sequencing.
9. Obtain explicit go/no-go approval before implementation planning becomes engineering work.

## 5. M10 deliverables

- Corrected and internally consistent project status documentation.
- A current documentation validation record.
- A v0.2 product statement and explicit non-goals.
- A supported Python/OS and compatibility policy proposal.
- A report schema and diagnostic-code evolution policy.
- A scored candidate assessment with evidence and rationale.
- Data provenance, freshness, offline and confidence policy.
- Security/privacy threat review for selected capabilities.
- Performance/resource baseline proposal and regression method.
- Feature-level requirements, dependencies, test strategy and acceptance criteria for selected scope.
- A prioritised v0.2 proposal, deferred-feature list and implementation sequence.
- Explicit owner go/no-go decision.

## 6. Acceptance and exit gate

M10 planning is complete only when:
- All deliverables above are recorded and reviewed.
- Proposed features have bounded scope, non-goals and testable acceptance criteria.
- Evidence and confidence claims are explicit and do not overstate analyzer accuracy.
- Compatibility and report evolution impacts are documented.
- Security, privacy, offline and performance implications are addressed.
- Selected and deferred features are clearly distinguished.
- The repository owner explicitly approves or rejects the v0.2 scope.

Completion of planning does not itself authorise coding, issue creation, milestone creation, release scheduling, publication or changes to v0.1.0.

## 7. Protected boundaries during planning

| Area | Planning restriction |
|---|---|
| src/nodemedic/ | No changes |
| v0.1.0 tag and GitHub Release | No movement, replacement or asset upload |
| docs/distribution-decision.md | Preserve the approved GitHub-only decision; any reconsideration requires separate approval |
| .github/workflows/packaging.yml | Do not change until CI scope is explicitly approved |
| tests/fixtures/m9/ and M9 expected results | Preserve as the M9 regression baseline |
| External Comfyroll workflow files | Do not commit or redistribute |

## 8. Open decisions

The following require discussion and owner decisions during planning:
- Which user problem should define v0.2's central value?
- Should the initial release focus on workflow portability and dependencies?
- Which model and custom-node metadata sources are acceptable?
- Is local environment comparison necessary for v0.2, or should it be deferred?
- What report schema compatibility guarantees should consumers receive?
- Which Python versions and operating systems should be actively supported?
- Should direct feature-branch pushes run packaging CI?
- What measurable performance targets are realistic for representative workflows?
- Is human independent review required before making stronger analyzer-accuracy claims?

Until these decisions are resolved and the exit gate is approved, M10 remains a planning proposal.
