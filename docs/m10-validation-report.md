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

| Corpus | Origin | Use | Evidence strength | Limitation |
|---|---|---|---|---|
| M9 synthetic corpus | Six maintainer-authored fixtures across five structural categories | Deterministic regression tests and expected reports | Maintainer-authored structural regression evidence | Not an independent oracle; no FP/FN rate |
| M10 UI fixtures | Seven maintainer-authored synthetic saved-UI structures | Optional/unknown fields, groups, widget variants, unknown node types and malformed field structures | Deterministic parser/format regression evidence | Not exported from identified ComfyUI versions |
| External Comfyroll templates | `Suzie1/Comfyroll-Workflow-Templates`, pinned commit `d08ac834df18f1348a29539d196d7b9b67bc2138` | Six external templates opened in ComfyUI by the owner | Supplementary visual-open evidence | Not committed to NodeMedic; visual opening is not semantic validation or workflow runtime execution |
| M10 v0.1 golden reports | Captured v0.1 CLI outputs in `tests/fixtures/expected-v01/` | Backward-compatibility comparisons | Exact expected-output regression evidence for six selected report cases | Does not prove compatibility with every external JSON consumer |

External Comfyroll source is not vendored. Workflow contents remain outside the NodeMedic repository.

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
- Standalone `PERFORMANCE.json`, SBOM, licence notices, build info and checksums for both platforms; CycloneDX 1.6 SBOM schema validation is now a required standalone workflow step.

The final source correction is on branch head `f7b334e442ca8cff4905e5965af008ce8be138e71fc358adf3dfd1b81dc8a936`. Exact-head workflow reruns for this SHA are pending; earlier successful runs on `5065298...` are historical evidence only and do not verify this final tip. CI configuration is not itself evidence of success.

## 5. Independent validation

**Status: Pending.**

No independent human reviewer has been assigned. A reviewer must not have authored the relevant parser/rules or expected-result labels. The reviewer should:
- inspect the supported-format contract and synthetic expected results;
- review representative external workflow cases where redistribution rights permit;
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

M10-B is implemented with bounded synthetic and supplementary external visual evidence. M10-E has selected golden compatibility cases. M10-F has focused resilience controls. M10-D has build/test workflows and metadata assembly. These packages remain subject to exact-head CI and independent human review. M10-G and M10-J are not complete until the independent reviewer and owner disposition/acceptance steps are recorded.
