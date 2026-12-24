# M10 supplementary workflow validation record

**Record date:** 2026-12-24
**Purpose:** Record the scope, outcome, handling restrictions and limitations of supplementary local validation using mixed-origin ComfyUI saved-workflow samples (externally sourced and owner-assembled).
**Evidence location:** Raw inputs and detailed machine-generated results are retained locally by the project owner, outside this repository.

## 1. Scope and handling

A set of nine saved-workflow JSON samples was supplied for read-only, local format-compatibility checks. The samples included externally sourced material and owner-assembled graphs. They were used only to investigate serialization variations and exercise NodeMedic's static parser and analyzer.

The raw samples, generated per-input reports and detailed validation outputs are not part of NodeMedic. They must not be copied into the repository, committed test fixtures, documentation examples, issue/PR attachments, package distributions or release assets.

This public project record intentionally does not identify individual workflows, model assets, custom-node packages, source filenames, upstream URLs or asset hashes. Those details are not necessary to describe NodeMedic's generic format-compatibility evidence and are not suitable for publication as a dependency or redistribution inventory.

## 2. Provenance, permissions and sanitisation

The sample set is mixed-origin. Exact upstream identities, authorship, export dates, backend ComfyUI versions and permissions for redistribution have not been established for all inputs. Owner-reported authorship of manually assembled graphs does not establish rights to redistribute third-party nodes, extensions, models, weights or embedded components.

A preliminary automated pattern scan was performed against the raw inputs. It was not a complete human review and did not include a dedicated high-entropy secret detector. It therefore does not certify that the inputs are free of credentials, personal data, private prompts, proprietary content, internal identifiers or other sensitive material.

**Disposition: NOT CLEARED FOR REDISTRIBUTION OR COMMERCIAL BUNDLING.** The raw samples remain local and read-only. No public reuse is authorised by this validation record.

## 3. Validation outcome

The initial batch analysis identified a serialization variation: root-graph links used the conventional six-element array representation, while links within some nested subgraph definitions used structured objects. The parser originally accepted only array-form links in those nested definitions, causing valid-looking structures to be reported as malformed and producing cascading diagnostics.

The implementation was corrected to accept the structured link representation only within subgraph definitions, while retaining array-only handling for root-graph links. Regression coverage verifies valid structured subgraph links, malformed or incomplete structured links, and rejection of object-form links in the root graph.

After the correction:

- All nine samples completed individual JSON-format checks with exit code 0.
- The batch scan completed with 9 clean inputs, 0 errors, 0 warnings and 0 input failures.
- Individual reports matched their corresponding batch-report entries.
- SHA-256 checks before and after validation confirmed that the raw inputs were unchanged.
- The full Python test suite passed: 176 tests.
- Documentation checks, Python compilation and `git diff --check` passed at the time of the recorded local verification.

These results demonstrate handling of the observed serialization variation. They do not establish broad ComfyUI-version compatibility, semantic correctness, independent expected-result accuracy, custom-node correctness, model availability or workflow runtime compatibility.

## 4. Performance observations

The local parser-plus-engine measurements for these small samples ranged from approximately 0.0011 to 0.0075 seconds per input. Python `tracemalloc` reported approximately 10.13 MiB peak traced allocation per run; this is not process RSS.

A separate synthetic 20,000-node benchmark completed in approximately 0.552 seconds with 15.36 MiB of Python-traced peak allocation, within the configured 15-second and 128-MiB regression budgets. Synthetic results do not replace representative production workload measurements.

## 5. Evidence classification

- **Established:** nine local read-only inputs were scanned; the observed nested-link serialization variation was reproduced and addressed; the corrected implementation passed the recorded local corpus checks and regression suite; original inputs remained unchanged and outside the repository.
- **Not established:** complete upstream provenance, exact backend versions, redistribution permissions, complete sanitisation, independent expected-result labels, universal format compatibility or runtime compatibility.
- **Acceptance treatment:** supplementary exploratory evidence only. It is not a permission-cleared public corpus and does not independently satisfy M10-G.

## 6. NodeMedic example policy

NodeMedic may include examples only when they are independently authored for this project or when the project has documented permission covering the exact material and intended distribution. Each example must be reviewed for the licences and provenance of its graph content, referenced components, custom-node implementations and embedded assets.

Do not include third-party workflows merely because they are publicly downloadable, open successfully in ComfyUI, were supplied by a contributor, or were used during local testing. Where rights are unclear, use a newly authored synthetic example that demonstrates the required structure without copying third-party content.

**Overall disposition:** supplementary validation inputs are excluded from NodeMedic's public repository and distributions. M10-G remains open for independent review and permission-cleared evidence.
