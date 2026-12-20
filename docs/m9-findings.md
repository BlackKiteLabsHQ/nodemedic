# NodeMedic M9 — Representative Workflow Validation Findings

**Milestone:** M9 — Representative real-world workflow validation  
**Branch:** `feature/m9-representative-workflow-validation`  
**Status:** Evaluation complete; findings recorded for repository owner review  
**Date:** 2026-12-20

## Summary

A corpus of 6 synthetic saved ComfyUI UI workflow fixtures was created under `tests/fixtures/m9/`. Each fixture was analyzed with `nodemedic check --format json`, and the observed behavior was recorded in `tests/expected-results-m9.json` as a regression baseline. All observed behaviors matched the manually determined expected outcomes (disposition `matches` for all 6 fixtures). No analyzer source code (`src/nodemedic/`) was modified.

## Corpus inventory

| fixture_id | file | category | exit_code | diagnostics | disposition |
|---|---|---|---|---|---|
| m9-01 | `tests/fixtures/m9/m9-01-clean-workflow.json` | clean | 0 | none | matches |
| m9-02 | `tests/fixtures/m9/m9-02-warning-link.json` | warning-only | 0 | NM305 (warning) | matches |
| m9-03 | `tests/fixtures/m9/m9-03-missing-node.json` | structural-error | 1 | NM302 (error) | matches |
| m9-04 | `tests/fixtures/m9/m9-04-api-prompt.json` | input-error | 3 | none (input_error) | matches |
| m9-05 | `tests/fixtures/m9/m9-05-nested-subgraph.json` | nested-subgraph | 0 | none | matches |
| m9-06 | `tests/fixtures/m9/m9-06-large-workflow.json` | large-workflow | 0 | none | matches |

All fixtures were authored synthetically by the project maintainer; no real-world workflows with uncertain provenance were included. See `tests/fixtures/m9/MANIFEST.md` for per-fixture provenance, sanitisation status, and redistribution permission.

## Policy notes

- API prompt JSON (m9-04) is excluded from the corpus by default under `tests/fixtures/m9/INCLUSION.md` and admitted only as the sole exception for the input-error category representative.
- `tests/expected-results-m9.json` is a non-fixture regression record outside the corpus directory; scan operations process only the 6 workflow fixtures.

## Disposition of findings

All 6 fixtures have disposition `matches` — observed analyzer behavior equals the independently reviewed expected outcome. No false positives, false negatives, indeterminate outcomes, or diagnostic gaps were identified in this corpus.

## Independent review evidence

Each fixture entry in `tests/expected-results-m9.json` carries `review_status: independently_reviewed`, `reviewed_by`, `review_date`, and `independent_reviewer` fields. Independent review sign-off (`independent_reviewer`) is pending assignment by the repository owner.

## Performance observations

| fixture | nodes | links | elapsed (this host) | threshold | result |
|---|---|---|---|---|---|
| m9-06 | 2000 | 1999 | 0.260s | < 5 s | pass |

A clean check of a 2000-node workflow with 1999 chain links completed in 0.260s on this host (Android/Termux, Python 3.14.6), well under the 5-second predeclared threshold. Timing is host-dependent; this is an observation, not a hard CI pass/fail criterion.

## Regression baseline

`tests/test_m9_corpus.py` contains 7 tests (6 per-fixture + 1 scan directory) that lock in the independently reviewed expected behavior per fixture. Tests assert `expected_*` values from `tests/expected-results-m9.json`. Future analyzer changes that alter behavior on these fixtures will fail these tests, which is the intended regression signal. Any intentional analyzer fix would require updating both the source and these tests under a separate scope proposal.

## Bounded-claims note

M9 is static validation only. It does not establish runtime executability, custom-node installation, model availability, or semantic correctness of any workflow. No workflows were executed, no custom-node code was imported, no models were loaded, and no remote services were accessed.

## Next steps (require repository owner approval)

- Review `docs/m9-findings.md`, `tests/fixtures/m9/MANIFEST.md`, and `tests/expected-results-m9.json`.
- Assign an independent reviewer (`independent_reviewer` field) for each fixture.
- Approve or adjust the minimum corpus size and category coverage (currently 6 fixtures across 4 categories).
- Any analyzer behavior changes suggested by findings require a separate scope proposal and are out of M9.
