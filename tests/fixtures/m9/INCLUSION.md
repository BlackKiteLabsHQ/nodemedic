# M9 Corpus — Inclusion / Exclusion Policy

This directory holds the NodeMedic M9 (Representative real-world workflow validation) corpus of saved ComfyUI UI workflow JSON fixtures.

## Inclusion criteria

1. **Format:** Only saved ComfyUI UI workflow JSON documents are admitted. A valid fixture must be a JSON object (dict at root) containing a `nodes` key whose value is a list, and a `links` key whose value is a list or null. API prompt JSON (dict keyed by node ID string with `class_type`) is explicitly excluded **except** when admitted as the input-error category representative (m9-04-api-prompt.json), which is the sole exception to this rule and is documented in `tests/expected-results-m9.json`.
2. **Provenance:** Every fixture must have a documented source in `MANIFEST.md`. Fixtures authored synthetically by the project maintainer require no external provenance. Fixtures sourced from real workflows require written redistribution permission recorded in `MANIFEST.md`.
3. **Sanitisation:** No fixture may contain personal file paths, usernames, tokens, private URLs, credentials, API keys, or proprietary workflow content. All fixtures must be reviewed and marked sanitised before admission.
4. **Minimum corpus:** At least 6 fixtures across at least 4 of these categories: clean, warning-only, structural-error, input-error, nested-subgraph, large-workflow.
5. **Static-only:** Fixtures are for static validation only. No fixture is executed, imported, or loaded into ComfyUI as part of M9.

## Exclusion criteria

- Any fixture with uncertain provenance or redistribution rights is excluded and recorded as excluded in `MANIFEST.md`.
- Any fixture containing secrets, personal data, or unlicensed content is rejected.
- API prompt JSON documents are excluded from this corpus, **except** when admitted as the input-error category representative (m9-04-api-prompt.json), which is the sole exception and is documented in `tests/expected-results-m9.json`.
- The file `tests/expected-results-m9.json` is a non-fixture regression record outside this directory; it is not a workflow fixture and is excluded from corpus counts.

## Review

Each admitted fixture must be recorded in `MANIFEST.md` with a review outcome, reviewer, and review date before it is linked from regression tests.