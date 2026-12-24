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
- External real-world ComfyUI workflow validation (externally sourced workflow samples) is supplementary evidence only, not a committed regression corpus and not a full ComfyUI runtime compatibility test.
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

A set of six externally sourced saved-workflow samples was analysed as supplementary evidence. The samples were not committed, redistributed or used as the regression corpus. Their individual identities and upstream source are intentionally not enumerated in this repository documentation.

**Environment:** NodeMedic 0.1.0, Python 3.14.6, Android 15 / aarch64 / Termux. The source ComfyUI version was not recorded.

**Aggregate results:**

| Samples | Clean | With diagnostics | Parser failures/crashes | Approximate duration |
|---:|---:|---:|---:|---:|
| 6 | 4 | 2 | 0 | ~0.20s per sample on test host |

Two samples contained serialized missing-endpoint references. Three NM302 diagnostics were reported for each affected sample. The serialized inconsistencies were structurally observable, but author intent was not established. No ground-truth oracle was available, so the diagnostics cannot be classified as true positives or false positives.

**Visual-open observation:** The repository owner imported all six samples into ComfyUI. All six opened with the expected layout and grouping, and no visual errors were observed. The ComfyUI version was not recorded. This is a visual display check only; it does not establish workflow execution, node availability, model availability or semantic correctness.

No raw external workflow contents are included in the repository. The evidence is supplementary only and is not a permission-cleared corpus for redistribution.

## Corpus scope and limitations

- The committed corpus consists of 6 synthetic maintainer-authored fixtures across 5 categories (clean, warning-only, structural-error, nested-subgraph, large-workflow). This is the approved M9 committed regression corpus.
- The 2000-node fixture is a synthetic structural stress fixture with branching and multiple connection types. It is not evidence of representative real-world workflow performance or topology.
- The nested-subgraph fixture includes explicit `inputs`/`outputs` metadata, GraphInput (-10) and GraphOutput (-20) boundary nodes, internal links, and connected root-level inputs and outputs. A dedicated test guards those relationships. This tests fixture structure and the analyzer's current static traversal; it does not establish that the workflow can execute in ComfyUI.
- M9 is static validation only. It does not establish runtime executability, custom-node installation, model availability, node-class compatibility, or semantic correctness.
- API prompt JSON is excluded from the saved UI workflow corpus and remains a separate negative-input test at `tests/fixtures/workflows/unsupported/api_format.json`.
- External real-world validation is supplementary evidence. It is not a committed regression corpus and does not establish runtime compatibility.

## Disposition and accuracy claims

All 6 committed fixtures currently have disposition `matches`: observed analyzer output equals the maintainer-authored expected baseline. **No independent false-positive or false-negative assessment has been performed.** The corpus is too small and synthetic to support claims about analyzer accuracy, sensitivity, specificity, or absence of diagnostic gaps. No such accuracy claim is made by this evaluation.

The supplementary external template validation produced NM302 diagnostics on two Modular workflows, but without a ground-truth oracle these cannot be classified as true positives or false positives. The missing-node references were confirmed structurally, but author intent was not established.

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
- Analyzer behavior remains frozen; external workflow contents remain outside the repository.

M9 is complete. Any analyzer behavior changes require a separate scope proposal. Supplementary external workflow validation remains supplementary evidence only.
