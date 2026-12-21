# NodeMedic M9 — Representative Workflow Validation Findings

**Milestone:** M9 — Representative workflow validation  
**Branch:** `feature/m9-representative-workflow-validation`  
**Status:** Complete; approved synthetic-corpus scope, supplementary external validation, audit corrections and final CI/packaging verification passed
**Date:** 2026-12-21

## Summary

The M9 committed regression corpus contains 6 synthetic saved ComfyUI UI workflow fixtures under `tests/fixtures/m9/`. Each fixture was analyzed with `nodemedic check --format json`; maintainer-authored expected outcomes are recorded in `tests/expected-results-m9.json`. The regression suite compares exact stable diagnostic fields (code, severity, title, message, JSON path, node ID and link ID), ordered diagnostic counts/codes, workflow status, summary counts, and analysis-error details. No analyzer source code (`src/nodemedic/`) was modified.

A `matches` disposition means only that the current analyzer output matches the maintainer-authored expected baseline. It is not an independent assessment that the analyzer's result is correct.

The repository owner approved the following scope model on 2026-12-21:

- The six maintainer-authored synthetic fixtures are the committed regression corpus.
- External real-world ComfyUI workflow validation (Comfyroll templates) is supplementary evidence only, not a committed regression corpus and not a full ComfyUI runtime compatibility test.
- External workflow contents remain outside the NodeMedic repository.

## Corpus inventory

| fixture_id | file | category | exit_code | diagnostics | disposition |
|---|---|---|---|---|---|
| m9-01 | `tests/fixtures/m9/m9-01-clean-workflow.json` | clean | 0 | none | matches |
| m9-02 | `tests/fixtures/m9/m9-02-warning-link.json` | warning-only | 0 | NM305 (warning) | matches |
| m9-03 | `tests/fixtures/m9/m9-03-missing-node.json` | structural-error | 1 | NM302 (error) | matches |
| m9-05 | `tests/fixtures/m9/m9-05-nested-subgraph.json` | nested-subgraph | 0 | none | matches |
| m9-06 | `tests/fixtures/m9/m9-06-large-workflow.json` | large-workflow | 0 | none | matches |
| m9-07 | `tests/fixtures/m9/m9-07-clean-multi-link.json` | clean | 0 | none | matches |

All 6 fixtures were authored synthetically by the project maintainer. No real-world workflows are included in the committed corpus. See `tests/fixtures/m9/MANIFEST.md` for fixture provenance and review status.

## External real-world validation (supplementary evidence)

The following external validation was performed as supplementary evidence. It is not a committed regression corpus, does not establish runtime compatibility, and does not replace the synthetic fixtures.

**Source information:**

- Repository: https://github.com/Suzie1/Comfyroll-Workflow-Templates
- Source branch: `main`
- Source commit: `d08ac834df18f1348a29539d196d7b9b67bc2138`
- Retrieval: `2026-12-21T07:09:15+02:00`
- Environment: NodeMedic 0.1.0, Python 3.14.6, Android 15 / aarch64 / Termux

**Results (6 of 6 workflows downloaded and analysed successfully):**

| Workflow | Nodes | Links | Exit Code | Status | Diagnostics | Duration |
|---|---|---|---|---|---|---|
| Comfyroll_Advanced_Template_v2.json | 127 | 152 | 0 | clean | 0 | ~0.20s |
| Comfyroll_Intermediate_Template_v2.json | 95 | 116 | 0 | clean | 0 | ~0.20s |
| Comfyroll_Modular_Template.json | 191 | 248 | 1 | issues_found | 3 NM302 | ~0.21s |
| Comfyroll_Modular_Template_v2.json | 178 | 235 | 1 | issues_found | 3 NM302 | ~0.21s |
| Comfyroll_Pro_Template.json | 174 | 201 | 0 | clean | 0 | ~0.21s |
| Comfyroll_Simple_Template_v2.json | 44 | 53 | 0 | clean | 0 | ~0.20s |

**Observations:**

- All six were valid saved ComfyUI UI-format JSON workflows. No parser failures or analysis crashes occurred.
- Four workflows completed cleanly with zero diagnostics.
- Two Modular workflows produced three `NM302` missing-node diagnostics each. The missing nodes (39, 615, 631) were confirmed structurally absent from the workflow files, but workflow author intent was not established.
- Analysis times were approximately 0.20 seconds per workflow on the test host.
- No ground-truth oracle was available to establish diagnostic false-positive or false-negative rates.
- External workflow contents remain outside the NodeMedic repository.

**ComfyUI visual-open validation (repository-owner observation):**

On 2026-12-21, the repository owner imported all six templates listed above into ComfyUI. All six opened with the expected layout and grouping, and no visual errors were observed. The ComfyUI version was not recorded. This is a user-performed visual-open/display check only; it does not establish workflow execution, node availability, model availability, or semantic correctness. The result is also recorded in `tests/m9-external-validation.json`.

This section records external validation evidence only. It does not constitute a committed regression corpus, does not demonstrate runtime executability, and does not establish a full ComfyUI runtime compatibility profile.



**Direct structural investigation of the two Modular templates:**

The two external JSON files were retrieved independently from the pinned source commit and their serialized node/link records were inspected directly. Both files contain the same two stale link records, which account for the three `NM302` missing-node diagnostics per workflow:

| Link ID | Serialized record | Structural observation |
|---|---|---|
| 578 | `[578, 39, 0, 223, 1, "LATENT"]` | Source node 39 is absent. Target node 223 exists, but its `latent2` input refers to link 2698, not 578. The active serialized connection is `[2698, 964, 0, 223, 1, "LATENT"]`. Link 578 is therefore stale connection metadata, not the connection currently referenced by that target socket. |
| 1839 | `[1839, 615, 0, 631, 1, "PIPE_LINE"]` | Both endpoint nodes 615 and 631 are absent. No surviving node input or output references link 1839. It is an orphaned serialized link record; the original author intent cannot be established from the file. |

The two files each contain 191/178 nodes and 248/235 links respectively. The missing-endpoint findings are genuine under NodeMedic's strict serialized-graph integrity rule: every link endpoint must resolve to a node. This explains the analyzer output; it does not establish that either workflow's visible graph is unusable.

The repository owner separately imported all six templates into ComfyUI and observed that both Modular templates, like the other four, opened with the expected layout and grouping and showed no visual errors. These observations are compatible: stale/orphaned serialized link records can coexist with a visually intact graph when the surviving node sockets do not reference those records. This is an interpretation of the inspected JSON plus the visual observation, not a claim about undocumented ComfyUI internals.

**Disposition:** retain the `NM302` findings as structural-integrity diagnostics. Do not label them false positives, suppress them, or infer that the workflows fail to open. Documentation and user-facing explanations must distinguish serialized structural inconsistency from visual-open success. No external workflow content is committed or reproduced here beyond the minimal link-record evidence needed to explain the finding.

## Corpus scope and limitations

- The committed corpus consists of 6 synthetic maintainer-authored fixtures across 5 categories (clean, warning-only, structural-error, nested-subgraph, large-workflow). This is the approved M9 committed regression corpus.
- The 2000-node fixture is a synthetic structural stress fixture with branching and multiple connection types. It is not evidence of representative real-world workflow performance or topology.
- The nested-subgraph fixture includes explicit `inputs`/`outputs` metadata, GraphInput (-10) and GraphOutput (-20) boundary nodes, internal links, and connected root-level inputs and outputs. A dedicated test guards those relationships. This tests fixture structure and the analyzer's current static traversal; it does not establish that the workflow can execute in ComfyUI.
- M9 is static validation only. It does not establish runtime executability, custom-node installation, model availability, node-class compatibility, or semantic correctness.
- API prompt JSON is excluded from the saved UI workflow corpus and remains a separate negative-input test at `tests/fixtures/workflows/unsupported/api_format.json`.
- External real-world validation is supplementary evidence. It is not a committed regression corpus and does not establish runtime compatibility.

## Disposition and accuracy claims

All 6 committed fixtures currently have disposition `matches`: observed analyzer output equals the maintainer-authored expected baseline. **No independent false-positive or false-negative assessment has been performed.** The corpus is too small and synthetic to support claims about analyzer accuracy, sensitivity, specificity, or absence of diagnostic gaps. No such accuracy claim is made by this evaluation.

The external Comfyroll validation produced NM302 diagnostics on two Modular workflows, but without a ground-truth oracle these cannot be classified as true positives or false positives. The missing-node references were confirmed structurally, but author intent was not established.

## Independent review evidence

Each fixture entry in `tests/expected-results-m9.json` carries `review_status: maintainer_authored` and `independent_reviewer: pending`. No independent reviewer, approval, review date, or sign-off has been assigned. Maintainer-authored expected results are not independent review and must not be represented as such.

An AI-assisted read-only audit was completed against the pre-correction PR head on 2026-12-21. It found no P0/P1 blocking implementation defect and identified three P2 recommendations: validate the visual-open and Modular structural evidence schema, remove redundant `observed_*` baseline fields, and normalize timestamp formatting. All three recommendations were implemented on the final PR head and verified by the final CI matrices. This AI-assisted audit is not human independent review or human sign-off. The per-fixture `independent_reviewer: pending` metadata remains accurate.

## Performance observations

| fixture | nodes | links | elapsed | interpretation |
|---|---|---|---|---|
| m9-06 | 2000 | 1999 | not asserted in CI | synthetic stress fixture; host-dependent |

No predeclared performance threshold has been approved. Any timing recorded outside CI is a host-specific observation and must include the exact command, Python version, platform, and relevant limitations. It is not a pass/fail criterion.

## Regression baseline

`tests/test_m9_corpus.py` compares the analyzer output against `expected_*` fields in `tests/expected-results-m9.json`. The baseline includes exact diagnostic identity and content fields, analysis status, workflow status, aggregate diagnostic counts, and analysis-error type/message/file. A dedicated structural test checks the nested-subgraph boundary mappings and root-level connections.

Future analyzer changes that alter these outcomes will fail the regression tests. Any intentional analyzer fix requires a separate scope proposal; M9 does not authorize changes to `src/nodemedic/`.

## Completion record

- Repository-owner approval to complete M9 and squash-merge PR #9 was explicitly provided on 2026-12-21.
- Final corrected implementation and documentation head: `5156b120ddd9dd373d51901cc786c6d609f1ad2f03b644091b6c0b777ac7c93d`.
- Final PR test matrix run `50752778952`: all four Ubuntu/Windows × Python 3.10/3.14 jobs passed.
- Final PR packaging matrix run `50752779077`: all four Ubuntu/Windows × Python 3.10/3.14 jobs passed, including wheel/sdist builds, metadata checks, artifact inspection, and clean-install smoke tests.
- The three P2 audit recommendations were implemented. No P0/P1 blocking defect was identified in the reviewed M9 changes.
- Human independent review remains unassigned; maintainer-authored baselines and the AI-assisted audit are not represented as human sign-off.
- Analyzer behavior remains frozen; external Comfyroll workflow contents remain outside the repository.

M9 is complete. Any analyzer behavior changes require a separate scope proposal. External Comfyroll validation remains supplementary evidence only.
