# M10 Validation Report — v0.2 Candidate

**Candidate branch:** `feature/m10-v0.2-planning`
**PR:** [#10](https://github.com/BlackKiteLabsHQ/nodemedic/pull/10)
**Status:** Evidence record in progress; not an acceptance sign-off.

## 1. Validation scope

This report separates:
1. Saved UI format compatibility.
2. Static structural-analysis behavior.
3. Runtime compatibility with ComfyUI, custom nodes and models.

NodeMedic v0.2 claims only the first two within the tested input structures. It does not execute workflows or prove the third.

## 2. Corpus and expected-result provenance

The project uses a maintainer-authored synthetic corpus as its deterministic regression basis. Supplementary local checks were also performed against nine externally sourced and owner-supplied saved-workflow samples. These samples were used read-only to investigate serialization variations; their raw contents and detailed per-input outputs remain outside the repository.

| Corpus | Origin | Use | Evidence strength | Limitation |
|---|---|---|---|---|
| M9 synthetic corpus | Maintainer-authored fixtures across five structural categories | Deterministic regression tests and expected reports | Maintainer-authored structural regression evidence | Not an independent oracle; no FP/FN rate |
| M10 UI fixtures | Seven maintainer-authored synthetic saved-UI structures | Optional/unknown fields, groups, widget variants, unknown node types and malformed field structures | Deterministic parser/format regression evidence | Not exported from identified ComfyUI versions |
| Supplementary external samples | Nine externally sourced and owner-supplied saved-workflow JSON inputs, checked locally | Exploratory format-compatibility checks | Supplementary static-analysis evidence | Provenance, permissions and independent expected-result labels are incomplete; excluded from distribution |
| External visual-open checks | Six externally sourced templates opened locally by the owner | Supplementary visual-open observations | Owner-reported visual-open evidence | Not committed; visual opening is not semantic validation or workflow runtime execution |
| M10 v0.1 golden reports | Captured v0.1 CLI outputs in `tests/fixtures/expected-v01/` | Backward-compatibility comparisons | Exact expected-output regression evidence for six selected report cases | Does not prove compatibility with every external JSON consumer |

No third-party workflow contents are vendored or included in NodeMedic's repository, packages or release assets. See [M10 supplementary workflow validation record](m10-workflow-provenance.md) for the generic handling and evidence policy.

## 3. Current implementation validation

- Saved UI workflow format detection is heuristic and tested through public parser/CLI paths.
- API prompt JSON remains unsupported. Credible API-shaped input is heuristically classified and rejected with the controlled input error (exit code 3); API analysis is deferred to v0.3.
- The v0.1 JSON report fields and diagnostic meanings are covered by selected golden comparisons; the additive `format` field is documented.
- Parser limits (10 MiB, JSON depth 128, 100k nodes, 200k links, 10k subgraphs, subgraph depth 32), a cooperative 15-second analysis budget, batch scan limits (100k enumerated entries, 10k files/directories, depth 32, total 120 seconds), incremental `os.scandir()` traversal, symlink handling and atomic report output have focused regression tests in `tests/test_parser.py`, `tests/test_cli.py` and `tests/test_scanner.py`. A deterministic parser stack-observer test covers wide arrays and dictionaries.
- Synthetic performance cases are defined for 100, 5,000 and 20,000 nodes. The large-case budget is 15 seconds and 128 MiB of Python-traced allocations. This is a broad regression budget, not a hardware-independent performance claim.
- Standalone binary size, first-invocation latency and peak working set/RSS are collected per target in `PERFORMANCE.json`.

## 4. Required exact-head CI evidence

The following must be recorded from the final PR head, not an earlier commit:

- Ubuntu and Windows tests on Python 3.10, 3.12 and 3.14.
- Ubuntu and Windows packaging validation on Python 3.10, 3.12 and 3.14.
- Linux x86-64 standalone build and network-disabled Ubuntu 22.04 smoke tests.
- Windows x86-64 standalone build and no-Python-on-PATH smoke tests.
- Benchmark JSON artifacts for each test matrix job.
- Standalone `PERFORMANCE.json`, SBOM, licence notices, build info and checksums for both platforms; CycloneDX 1.6 SBOM schema validation is a required standalone workflow step.

Exact-head workflow evidence must be tied to the final candidate SHA. CI configuration is not itself evidence of success.

## 5. Independent validation

**Status: Pending.**

No independent human reviewer has been assigned. A reviewer must not have authored the relevant parser/rules or expected-result labels. The reviewer should:
- inspect the supported-format contract and synthetic expected results;
- review representative external workflow cases only where review and handling are authorised;
- record false positives, false negatives and indeterminate outcomes with reproducible evidence;
- review parser/security behavior and any diagnostics disagreements;
- sign and date the review record.

AI-assisted review, including this report, is not a substitute for that human review.

## 6. Claims explicitly not made

- No false-positive or false-negative rate.
- No broad ComfyUI-version compatibility guarantee.
- No proof of semantic correctness for all third-party/custom nodes.
- No workflow runtime compatibility guarantee.
- No security certification, penetration-test result or packet-capture audit.
- No universal Linux compatibility claim beyond the declared Ubuntu 22.04/glibc 2.35 baseline.
- No Windows code-signing or antivirus-reputation guarantee.

## 7. Disposition

M10-B is implemented with bounded synthetic and supplementary external format evidence. M10-E has selected golden compatibility cases. M10-F has focused resilience controls. M10-D has build/test workflows and metadata assembly. These packages remain subject to exact-head CI and independent human review. M10-G and M10-J are not complete until the independent reviewer and owner disposition/acceptance steps are recorded.

## 8. Supplementary local workflow checks — 2026-12-24

Nine saved-workflow JSON inputs were checked locally as read-only samples. The raw inputs and generated reports remain outside the NodeMedic repository. They are not permission-cleared for redistribution and are not included in any project artifact.

The initial batch analysis returned 362 diagnostics (142 errors and 220 warnings) across five inputs. Inspection showed a serialization variation: root-graph links used six-element arrays, while links inside some nested subgraph definitions used structured objects. The analyzer accepted only array-form links in subgraphs, so these structures were classified as malformed and caused cascading warnings.

The implementation was corrected to normalize structured link objects for subgraph validation while retaining six-element arrays for root-graph links. Object-form links remain rejected in the root graph. Regression tests cover valid structured subgraph links, malformed or incomplete objects, and rejection of object-form links in the root graph.

After the correction:
- All nine individual JSON checks returned exit code 0.
- The batch scan returned exit code 0: 9 clean inputs, 0 errors, 0 warnings and 0 input failures.
- Individual reports matched corresponding batch-report entries.
- All nine original SHA-256 hashes matched the pre-test baseline; source files were not modified.
- Full test suite: 176 passed on Python 3.14.4.
- Documentation checks, Python compile checks and `git diff --check` passed at the time of the recorded local verification.

### Performance observations

The parser-plus-engine measurements for these small inputs ranged from approximately 0.0011 to 0.0075 seconds per input. `tracemalloc` reported approximately 10.13 MiB peak traced allocation per run; this is not process RSS. These small inputs are not a representative upper-bound performance benchmark.

The separate synthetic benchmark passed its configured budgets: the 20,000-node case completed in approximately 0.552 seconds with 15.36 MiB Python-traced peak (limits: 15 seconds and 128 MiB). Synthetic measurements do not replace real-export performance evidence.

### Reproducibility and disposition

- Base implementation commit for the original observation: `51698c9d43b45add5d4bef7019e1c64abc7501c5f6d39721378d4ebe03ffa633`.
- The detailed per-input hashes, measurements and JSON reports are retained in the owner's local validation results directory, outside the repository.
- The correction was subsequently committed and exact-head CI-verified; see the exact-head update below.
- Independent expected-result review, permission-cleared representative evidence, owner disposition and explicit M10 acceptance remain pending.
- These are static-analysis checks. They do not establish workflow runtime compatibility, custom-node correctness or model availability.

## 9. Exact-head CI and evidence update — 2026-12-24

The object-form subgraph-link correction was committed and pushed at:

`1ec291efb8cf2c802209df55427253eb0abbe6e0b0adba031aaa117c6adf5029`

### Push-triggered CI

| Workflow | Run | Result | Matrix |
|---|---:|---|---|
| Tests | 349 — `51614450255` | **Passed** | Ubuntu + Windows; Python 3.10, 3.12, 3.14 (6 jobs) |
| Packaging validation | 190 — `51614450326` | **Passed** | Ubuntu + Windows; Python 3.10, 3.12, 3.14 (6 jobs) |
| Standalone binaries | 147 — `51614450272` | **Passed** | Windows x86-64 and Linux x86-64 (2 jobs) |

### PR-triggered CI on the same head

| Workflow | Run | Result |
|---|---:|---|
| Tests | 350 — `51614456663` | **Passed** |
| Packaging validation | 191 — `51614457369` | **Passed** |
| Standalone binaries | 148 — `51614456852` | **Passed** |

The test matrix passed compilation, unit tests, CLI verification, Markdown/link checks and synthetic performance regression benchmarks. Packaging validation built wheel and sdist artifacts, checked metadata, inspected package contents, and installed/smoke-tested both distributions in clean environments. Standalone jobs built Windows and Linux executables, assembled notices/SBOM/provenance/checksums, validated the CycloneDX 1.6 SBOM schema, verified checksums and completed platform-specific smoke tests, including the Linux network-disabled container test.

CI success verifies the workflow steps on that exact source commit. It does not itself complete a manual review of uploaded artifact contents, binary performance values, or release suitability. GitHub emitted non-failing Node.js 20 deprecation annotations for setup-python and upload-artifact actions (the runner forced Node.js 24).

### Current evidence and acceptance disposition

The nine supplementary samples produced clean static-analysis results after the parser correction. They remain exploratory evidence only. Their individual identities and dependency details are intentionally not enumerated in this project documentation. The sample set is not cleared for public redistribution or commercial bundling; the raw files and model assets remain outside the repository and release assets.

No independent expected-result reviewer has established TP/TN/FP/FN/indeterminate labels. M10-G and M10-J remain open. M10-A final disposition reconciliation and M10-I artifact/release evidence review also remain open. **M10 is not accepted, PR #10 has not been merged, and no release or release assets have been published.**
