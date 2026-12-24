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

## 4. Exact-head CI evidence

The six matrix jobs in Tests and Packaging validation and both standalone jobs passed on verified implementation head `79fb9a42ee4834a1af21f9635a5eb081057acdb697d64922cb168773ea422234`. Both push-triggered and PR-triggered workflows passed; exact run IDs and artifact inspection are recorded in section 10 below. Follow-up documentation, generated-bundle notice corrections and the extended standalone CLI contract test require a fresh run on the resulting head before final merge review.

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

M10-B is implemented with bounded synthetic and supplementary external format evidence. M10-E has selected golden compatibility cases. M10-F has focused resilience controls. M10-D has build/test workflows and metadata assembly. Exact-head CI and binary bundle inspection passed on verified head `79fb9a42`; independent human review and owner acceptance remain outstanding. M10-G and M10-J are not complete until the independent reviewer and owner disposition/acceptance steps are recorded.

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

- The original parser observation and local reproduction are retained in the owner's private validation log; the public record intentionally omits individual input identities and local source hashes.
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


## 10. Exact-head CI and artifact inspection — 2026-12-24

**Verified implementation head:** `79fb9a42ee4834a1af21f9635a5eb081057acdb697d64922cb168773ea422234`.

### Push-triggered and PR-triggered CI

| Workflow | Push run | PR run | Result |
|---|---:|---:|---|
| Tests | [51620098491](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51620098491) | [51620109714](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51620109714) | **6/6 jobs passed in each run** |
| Packaging validation | [51620098608](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51620098608) | [51620109766](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51620109766) | **6/6 jobs passed in each run** |
| Standalone binaries | [51620098566](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51620098566) | [51620109615](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51620109615) | **2/2 jobs passed in each run** |

The test and packaging matrices covered Ubuntu and Windows with Python 3.10, 3.12 and 3.14. Standalone targets were Windows x86-64 and Ubuntu 22.04/Linux x86-64. Tests included compileall, 176-test suite, CLI verification, Markdown/link checks and synthetic benchmark artifact generation. Packaging included wheel/sdist builds, metadata checks, contents inspection and clean-venv smoke tests. Standalone included build, SBOM schema validation, checksums and platform-specific smoke tests, including Linux execution in a network-disabled Ubuntu 22.04 container and Windows execution without Python on PATH. The extended CLI contract smoke test was added after this verified head. It passed locally against a Linux one-file build (PyInstaller 6.22.3/Python 3.14.9, host glibc 2.43), including help/version, restricted child PATH, check/scan commands, Unicode/spaced absolute and relative paths, JSON report output, input/output alias rejection, read-only input, exit codes 1/3 and a large input. The local generated README, CycloneDX 1.6 SBOM declaration and every generated bundle checksum also passed inspection. This does not replace the pending Windows and Ubuntu 22.04 exact-head CI run.

### Manual bundle inspection

Both standalone workflow artifacts were downloaded and inspected. Each contained the executable, NodeMedic licence, Python and PyInstaller licence notices, CycloneDX SBOM, `BUILD-INFO.txt`, `PERFORMANCE.json`, `README.txt` and `SHA256SUMS.txt`. Every listed file hash in both bundles was recomputed and matched. Both SBOMs declared CycloneDX 1.6 and identified the bundled Python 3.14.11 runtime and PyInstaller 6.22.3 bootloader. The workflow had already validated both SBOMs against the official CycloneDX 1.6 schema.

| Target | Executable size | First `--version` startup | 20,000-node analysis | Peak process working set/RSS |
|---|---:|---:|---:|---:|
| Windows x86-64 | 10,232,234 bytes | 0.717508 s | 0.924851 s | 6,733,824 bytes |
| Linux x86-64 | 24,514,736 bytes | 0.401459 s | 0.702503 s | 37,535,744 bytes |

The benchmark uses one synthetic graph with 20,000 nodes and no links; these are host-specific observations, not a representative workload distribution or universal performance guarantee. The measurement harness used the CI Python interpreter only to generate the workload and collect process metrics; the executable itself was smoke-tested without a Python runtime.

A representative Linux/Python 3.10 benchmark artifact was also inspected: 100/5,000/20,000-node cases completed in 0.0021/0.0947/0.4320 seconds with 10.01/10.00/17.31 MiB Python-traced peak allocation. Six benchmark artifacts were uploaded by the matrix; `tracemalloc` values are not process RSS.

### Updated acceptance status

- Exact-head test, packaging and standalone CI passed on the verified implementation head.
- Both standalone bundles and their checksums/notices/SBOM/performance records were manually inspected.
- The public supplementary workflow sample set remains excluded and is not cleared for redistribution or commercial bundling.
- M10-A source mapping to merged PR history is complete; final owner disposition remains open.
- M10-G independent human review remains open; AI-assisted review does not satisfy this gate.
- M10-J explicit owner acceptance remains open.
- The documentation and generated-bundle README corrections in this audit are subsequent changes and must pass fresh exact-head CI before merge review.

**Disposition:** M10 is not yet accepted or ready for merge. No merge, tag, release publication or release-asset upload is authorised by this report.
