# NodeMedic M9 — Representative Workflow Validation Findings

**Milestone:** M9 — Representative workflow validation  
**Branch:** `feature/m9-representative-workflow-validation`  
**Status:** Evaluation in progress; repository-owner decisions outstanding  
**Date:** 2026-12-21

## Summary

The current corpus contains 6 synthetic saved ComfyUI UI workflow fixtures under `tests/fixtures/m9/`. Each fixture was analyzed with `nodemedic check --format json`; maintainer-authored expected outcomes are recorded in `tests/expected-results-m9.json`. The regression suite compares exact stable diagnostic fields (code, severity, title, message, JSON path, node ID and link ID), ordered diagnostic counts/codes, workflow status, summary counts, and analysis-error details. No analyzer source code (`src/nodemedic/`) was modified.

A `matches` disposition means only that the current analyzer output matches the maintainer-authored expected baseline. It is not an independent assessment that the analyzer's result is correct.

## Corpus inventory

| fixture_id | file | category | exit_code | diagnostics | disposition |
|---|---|---|---|---|---|
| m9-01 | `tests/fixtures/m9/m9-01-clean-workflow.json` | clean | 0 | none | matches |
| m9-02 | `tests/fixtures/m9/m9-02-warning-link.json` | warning-only | 0 | NM305 (warning) | matches |
| m9-03 | `tests/fixtures/m9/m9-03-missing-node.json` | structural-error | 1 | NM302 (error) | matches |
| m9-05 | `tests/fixtures/m9/m9-05-nested-subgraph.json` | nested-subgraph | 0 | none | matches |
| m9-06 | `tests/fixtures/m9/m9-06-large-workflow.json` | large-workflow | 0 | none | matches |
| m9-07 | `tests/fixtures/m9/m9-07-clean-multi-link.json` | clean | 0 | none | matches |

All 6 fixtures were authored synthetically by the project maintainer. No real-world workflows with documented provenance and redistribution permission are included. See `tests/fixtures/m9/MANIFEST.md` for fixture provenance and review status.

## Corpus scope and limitations

- The corpus meets its synthetic fixture count/category floor (6 fixtures across 5 categories), but it does **not** meet the M9 roadmap requirement for suitably sanitised real-world workflows.
- The 2000-node fixture is a synthetic structural stress fixture with branching and multiple connection types. It is not evidence of representative real-world workflow performance or topology.
- The nested-subgraph fixture now includes explicit `inputs`/`outputs` metadata, GraphInput (-10) and GraphOutput (-20) boundary nodes, internal links, and connected root-level inputs and outputs. A dedicated test guards those relationships. This tests fixture structure and the analyzer's current static traversal; it does not establish that the workflow can execute in ComfyUI.
- M9 is static validation only. It does not establish runtime executability, custom-node installation, model availability, node-class compatibility, or semantic correctness.
- API prompt JSON is excluded from the saved UI workflow corpus and remains a separate negative-input test at `tests/fixtures/workflows/unsupported/api_format.json`.

## Disposition and accuracy claims

All 6 fixtures currently have disposition `matches`: observed analyzer output equals the maintainer-authored expected baseline. **No independent false-positive or false-negative assessment has been performed.** The corpus is too small and synthetic to support claims about analyzer accuracy, sensitivity, specificity, or absence of diagnostic gaps. No such accuracy claim is made by this evaluation.

## Independent review evidence

Each fixture entry in `tests/expected-results-m9.json` carries `review_status: maintainer_authored` and `independent_reviewer: pending`. No independent reviewer, approval, review date, or sign-off has been assigned. Maintainer-authored expected results are not independent review and must not be represented as such.

## Performance observations

| fixture | nodes | links | elapsed | interpretation |
|---|---|---|---|---|
| m9-06 | 2000 | 1999 | not asserted in CI | synthetic stress fixture; host-dependent |

No predeclared performance threshold has been approved. Any timing recorded outside CI is a host-specific observation and must include the exact command, Python version, platform, and relevant limitations. It is not a pass/fail criterion.

## Regression baseline

`tests/test_m9_corpus.py` compares the analyzer output against `expected_*` fields in `tests/expected-results-m9.json`. The baseline includes exact diagnostic identity and content fields, analysis status, workflow status, aggregate diagnostic counts, and analysis-error type/message/file. A dedicated structural test checks the nested-subgraph boundary mappings and root-level connections.

Future analyzer changes that alter these outcomes will fail the regression tests. Any intentional analyzer fix requires a separate scope proposal; M9 does not authorize changes to `src/nodemedic/`.

## Next steps — repository owner decision required

1. Decide whether to accept a synthetic-only corpus as a revised M9 acceptance criterion, or defer M9 until suitably sanitised real-world workflows with documented provenance and redistribution permission are available.
2. Assign an independent reviewer if independent validation is required. The review fields must remain pending until genuine review occurs.
3. Review the corpus size/category coverage and the bounded claims in this document.
4. Keep analyzer behavior changes out of M9; any such changes require a separate scope proposal.

Until these decisions are resolved, M9 remains incomplete and this PR is not a request to merge or mark the milestone complete.
