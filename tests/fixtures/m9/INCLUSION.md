# M9 Corpus — Inclusion / Exclusion Policy

This directory holds the NodeMedic M9 (Representative workflow validation) committed regression corpus of synthetic, maintainer-authored saved ComfyUI UI workflow JSON fixtures.

## Inclusion criteria

1. **Format:** Only saved ComfyUI UI workflow JSON documents are admitted. A valid fixture must be a JSON object (dict at root) containing a `nodes` key whose value is a list, and a `links` key whose value is a list or null. API prompt JSON (dict keyed by node ID string with `class_type`) is explicitly excluded from this corpus.
2. **Provenance:** Every committed fixture must be synthetic and authored by the project maintainer, with documented provenance in `MANIFEST.md`. External workflow content is not committed to the corpus.
3. **Sanitisation:** No fixture may contain personal file paths, usernames, tokens, private URLs, credentials, API keys, or proprietary workflow content. All fixtures must be reviewed and marked sanitised before admission.
4. **Minimum corpus:** Six synthetic maintainer-authored fixtures across at least 4 of these categories: clean, warning-only, structural-error, nested-subgraph, large-workflow.
5. **Static-only:** Fixtures are for static validation only. No fixture is executed, imported, or loaded into ComfyUI as part of M9.

## Exclusion criteria

- Any fixture with uncertain provenance or redistribution rights is excluded and recorded as excluded in `MANIFEST.md`.
- Any fixture containing secrets, personal data, or unlicensed content is rejected.
- External workflow content (including externally sourced workflow samples) is not committed to this corpus. External workflows may serve as supplementary test inputs during validation, but their contents must remain outside the repository.
- API prompt JSON documents are excluded from this corpus. API prompt JSON may be used as a separate negative-input test outside the saved UI workflow corpus.
- The file `tests/expected-results-m9.json` is a non-fixture regression record outside this directory; it is not a workflow fixture and is excluded from corpus counts.

## Review

Each admitted fixture must be recorded in `MANIFEST.md` with a review outcome before it is linked from regression tests. Review outcomes distinguish maintainer-authored expected results from independent review. The `independent_reviewer` field remains `pending` until an independent review has actually occurred. No reviewer, approval, date or sign-off is invented. A separate AI-assisted review is planned; that review is not human sign-off and has not been performed.
