# NodeMedic M9 — Representative Workflow Validation Findings

**Milestone:** M9 — Representative workflow validation
**Branch:** `feature/m9-representative-workflow-validation`  
**Status:** Evaluation in progress; findings recorded for repository owner review
**Date:** 2026-12-20

## Summary

A corpus of 6 synthetic saved ComfyUI UI workflow fixtures was created under `tests/fixtures/m9/`. Each fixture was analyzed with `nodemedic check --format json`, and the observed behavior was recorded in `tests/expected-results-m9.json` as a regression baseline. All observed behaviors matched the manually determined expected outcomes (disposition `matches` for all 6 fixtures). No analyzer source code (`src/nodemedic/`) was modified.

## Corpus inventory

| fixture_id | file | category | exit_code | diagnostics | disposition |
|---|---|---|---|---|---|
| m9-01 | `tests/fixtures/m9/m9-01-clean-workflow.json` | clean | 0 | none | matches |
| m9-02 | `tests/fixtures/m9/m9-02-warning-link.json` | warning-only | 0 | NM305 (warning) | matches |
| m9-03 | `tests/fixtures/m9/m9-03-missing-node.json` | structural-error | 1 | NM302 (error) | matches |
| m9-05 | `tests/fixtures/m9/m9-05-nested-subgraph.json` | nested-subgraph | 0 | none | matches |
| m9-06 | `tests/fixtures/m9/m9-06-large-workflow.json` | large-workflow | 0 | none | matches |
| m9-07 | `tests/fixtures/m9/m9-07-clean-multi-link.json` | clean | 0 | none | matches |

All fixtures were authored synthetically by the project maintainer; no real-world workflows with uncertain provenance were included. See `tests/fixtures/m9/MANIFEST.md` for per-fixture provenance, sanitisation status, and redistribution permission.

## Policy notes

- API prompt JSON (m9-04-api-prompt.json) is excluded from the saved UI workflow corpus under `tests/fixtures/m9/INCLUSION.md`. It is retained as a separate negative-input test outside the corpus (see "API prompt negative-input test" below).
- `tests/expected-results-m9.json` is a non-fixture regression record outside the corpus directory; scan operations process only the saved UI workflow fixtures.
- All 6 fixtures are maintainer-authored expected results. Independent review is pending; no reviewer, approval, date or sign-off has been assigned.

## Disposition of findings

All 6 fixtures have disposition `matches` — observed analyzer behavior equals the expected outcome recorded in `tests/expected-results-m9.json`. No false positives, false negatives, indeterminate outcomes, or diagnostic gaps have been confirmed for this corpus; such classifications require independent review and are not claimed here.

## Independent review evidence

Each fixture entry in `tests/expected-results-m9.json` carries `review_status: maintainer_authored` and `independent_reviewer: pending`. Independent review sign-off (`independent_reviewer`) is pending assignment by the repository owner. Maintainer-authored expected results are not independent review and must not be represented as such.

## Performance observations

| fixture | nodes | links | elapsed (this host) | result |
|---|---|---|---|---|
| m9-06 | 2000 | 1999 | host-dependent | completed |

Timing is host-dependent. No predeclared performance threshold has been approved; this is an observation, not a hard CI pass/fail criterion. Record the benchmark command, Python version, platform and relevant limitations when reporting results.

## API prompt negative-input test

API prompt JSON (dict keyed by node ID string with `class_type`) is not a saved UI workflow and is excluded from the corpus. A separate negative-input test verifies the analyzer rejects API prompt JSON at the acceptance gate with exit code 3 and an `input_error` analysis error, producing zero diagnostics. This test uses `tests/fixtures/workflows/unsupported/api_format.json` and is independent of the M9 corpus.

## Regression baseline

`tests/test_m9_corpus.py` contains tests that lock in the expected outcome per M9 fixture. Tests assert actual analyzer behavior against the expected_* values from `tests/expected-results-m9.json`. Future analyzer changes that alter behavior on these fixtures will fail these tests, which is the intended regression signal. Any intentional analyzer fix would require updating both the source and these tests under a separate scope proposal.

## Bounded-claims note

M9 is static validation only. It does not establish runtime executability, custom-node installation, model availability, or semantic correctness of any workflow. No workflows were executed, no custom-node code was imported, no models were loaded, and no remote services were accessed.

## Next steps (require repository owner approval)

- Review `docs/m9-findings.md`, `tests/fixtures/m9/MANIFEST.md`, and `tests/expected-results-m9.json`.
- Assign an independent reviewer (`independent_reviewer` field) for each fixture.
- Approve or adjust the minimum corpus size and category coverage (currently 6 fixtures across 5 categories).
- Any analyzer behavior changes suggested by findings require a separate scope proposal and are out of M9.
- The real-world workflow validation requirement described in the M9 roadmap remains unmet; no real-world workflow with documented provenance and redistribution permission is available. The repository owner must decide whether to accept the synthetic-only corpus or defer M9 until suitable real-world fixtures are available.
