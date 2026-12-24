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

The project uses a maintainer-authored synthetic corpus as its deterministic regression basis. Supplementary local checks were also performed against nine mixed-origin saved-workflow samples (externally sourced and owner-assembled). These samples were used read-only to investigate serialization variations; their raw contents and detailed per-input outputs remain outside the repository.

| Corpus | Origin | Use | Evidence strength | Limitation |
|---|---|---|---|---|
| M9 synthetic corpus | Maintainer-authored fixtures across five structural categories | Deterministic regression tests and expected reports | Maintainer-authored structural regression evidence | Not an independent oracle; no FP/FN rate |
| M10 UI fixtures | Seven maintainer-authored synthetic saved-UI structures | Optional/unknown fields, groups, widget variants, unknown node types and malformed field structures | Deterministic parser/format regression evidence | Not exported from identified ComfyUI versions |
| Supplementary external samples | Nine mixed-origin saved-workflow JSON inputs, checked locally | Exploratory format-compatibility checks | Supplementary static-analysis evidence | Provenance, permissions and independent expected-result labels are incomplete; excluded from distribution |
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

## 4. Historical exact-head CI evidence (pre-hardening candidate)

The six matrix jobs in Tests and Packaging validation and both standalone jobs passed on verified implementation head `1988cab7a207315b7cbc076c193f757f1ddc4cbc25f35773f46d8cf30cfe9e19`. Both push-triggered and PR-triggered workflows passed; exact run IDs and artifact inspection are recorded in section 10 below.

## 5. Independent validation — owner disposition

**Status: Not performed; independent-review requirement waived by the repository owner on 2026-12-24.**

No suitably qualified independent reviewer is available to the owner. The owner accepts the existing maintainer-authored synthetic regression corpus, automated test evidence and supplementary validation as sufficient for the intended v0.2 scope, and accepts the resulting evidence limitation.

**Limitation:** No blind independent assessment was performed. The expected-result labels remain maintainer-authored and have not been independently verified. This owner decision is not an independent review, does not turn the corpus into an independent oracle, and does not establish an independently measured TP/TN/FP/FN/indeterminate result. No accuracy percentage or broad compatibility guarantee is claimed. Supplementary external workflow samples remain excluded from public distribution and accuracy metrics.

The supported-format and static-analysis scope remains as stated in this report. NodeMedic does not execute workflows or establish runtime compatibility with ComfyUI, custom nodes or models. Any future independent-validation claim requires a separately completed review.

## 6. Claims explicitly not made

- No false-positive or false-negative rate.
- No broad ComfyUI-version compatibility guarantee.
- No proof of semantic correctness for all third-party/custom nodes.
- No workflow runtime compatibility guarantee.
- No security certification, penetration-test result or packet-capture audit.
- No universal Linux compatibility claim beyond the declared Ubuntu 22.04/glibc 2.35 baseline.
- No Windows code-signing or antivirus-reputation guarantee.

## 7. Historical disposition before the external code audit

M10-B is implemented with bounded synthetic and supplementary external format evidence. M10-E has selected golden compatibility cases. M10-F has focused resilience controls. M10-D has build/test workflows and metadata assembly. Exact-head CI and binary bundle inspection passed on verified head `e9922254`; M10-A final owner disposition, M10-G independent human review and M10-J explicit owner acceptance remain outstanding.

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


## 10. Historical exact-head CI and artifact inspection — 2026-12-24 (pre-hardening)

**Verified branch head:** 1988cab7a207315b7cbc076c193f757f1ddc4cbc25f35773f46d8cf30cfe9e19. The push workflows tested the branch head directly. PR workflows tested the PR merge result. This head includes documentation-only acceptance-scope clarification after the implementation changes; all six test jobs, six packaging jobs and both standalone jobs passed in both event types.

### Push-triggered and PR-triggered CI

| Workflow | Push run | PR run | Result |
|---|---:|---:|---|
| Tests | [51624488926](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51624488926) | [51624502020](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51624502020) | **6/6 jobs passed in each run** |
| Packaging validation | [51624488925](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51624488925) | [51624502040](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51624502040) | **6/6 jobs passed in each run** |
| Standalone binaries | [51624489244](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51624489244) | [51624501954](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51624501954) | **2/2 jobs passed in each run** |

The test and packaging matrices covered Ubuntu and Windows with Python 3.10, 3.12 and 3.14. Standalone targets were Windows x86-64 and Ubuntu 22.04/Linux x86-64. Both standalone workflows passed the extended CLI contract smoke test: help/version, restricted child PATH, check/scan, Unicode/spaced absolute and relative paths, JSON report output, input/output alias rejection, read-only input, exit codes 1/3 and large input. Linux also passed its network-disabled Ubuntu 22.04 container smoke test; Windows passed its no-Python-on-PATH smoke test. Both SBOMs validated against the official CycloneDX 1.6 schema, and both bundles passed checksum verification.

### Manual bundle inspection

The exact-head push artifacts `nodemedic-0.2.0-linux-x86_64-glibc-2.35` (artifact `17783079109`) and `nodemedic-0.2.0-windows-x86_64` (artifact `17784750125`) from [standalone run 51624489244](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51624489244) were downloaded and inspected. Each contained the executable, NodeMedic licence, Python and PyInstaller licence notices, CycloneDX SBOM, `BUILD-INFO.txt`, `PERFORMANCE.json`, `README.txt` and `SHA256SUMS.txt`. Every listed file hash in both bundles was recomputed and matched. Both SBOMs declared CycloneDX 1.6 and identified Python 3.14.11 and the PyInstaller 6.22.3 bootloader. `BUILD-INFO.txt` in both bundles recorded the exact branch head `1988cab7...`.

| Target | Executable size | First `--version` startup | 20,000-node analysis | Peak process working set/RSS |
|---|---:|---:|---:|---:|
| Windows x86-64 | 10,232,234 bytes | 0.691082 s | 1.116042 s | 6,729,728 bytes |
| Linux x86-64 | 24,514,736 bytes | 0.429317 s | 0.702343 s | 37,560,320 bytes |

The benchmark uses one synthetic graph with 20,000 nodes and no links; these are host-specific observations, not a representative workload distribution or universal performance guarantee. The measurement harness used CI Python 3.14.11 only to generate the workload and collect process metrics; the executable itself was smoke-tested without an installed Python runtime. Linux peak RSS and Windows peak working set are platform-specific measures.

A representative `performance-benchmark-ubuntu-latest-py3.10` artifact (`17782908047`) was also inspected: 100/5,000/20,000-node cases completed in 0.0020/0.0901/0.4083 seconds with 10.01/10.00/17.31 MiB Python-traced peak allocation. Six benchmark artifacts were uploaded by the matrix; `tracemalloc` values are not process RSS.

The generated `README.txt` explicitly documents PyInstaller one-file temporary extraction behavior, the Linux `noexec` limitation, the need for an execution-enabled `TMPDIR`, and the possibility of temporary extraction directories remaining after abnormal termination.

### Historical acceptance status at the pre-hardening candidate

- Exact-head push and PR test, packaging and standalone CI passed.
- Both standalone bundles and their checksums/notices/SBOM/performance records were manually inspected.
- The extended standalone CLI smoke test passed on both operating systems.
- Maintainer-authored synthetic workflows remain the deterministic regression and expected-result basis. Supplementary external samples remain excluded from public distribution and accuracy metrics.
- M10-A source mapping to merged PR history is complete; final owner disposition remains open.
- M10-G independent human review of the synthetic corpus and implementation remains open.
- M10-J explicit owner acceptance remains open.

**Disposition:** M10 implementation and technical CI gates are substantially complete, but M10 is not yet accepted or ready for merge. No merge, tag, release publication or release-asset upload is authorised by this report.

## 11. Post-external-audit hardening — 2026-12-24

A read-only independent audit of branch head 99dc986 identified parser exception handling, JSON resource-accounting, graph-validation, terminal-output, CLI output, build-measurement, CI pinning and documentation defects. The following corrections and regression tests have now been added:

| Finding | Correction |
|---|---|
| Large JSON integers could raise uncaught ValueError and abort a directory scan | Enforce a consistent 4,300-digit integer-token cap on Python 3.10+ and convert decoder ValueError into a controlled WorkflowInputError; add single-file and batch-scan regressions |
| NaN and Infinity extensions were accepted by json.loads | Reject non-RFC JSON constants using parse_constant |
| Subgraph list entries and list depth were omitted from parser accounting | Count subgraph list entries and account for list and child nesting depth |
| Conflicting graph links could target one input slot without NM305 | Compare the slot's stored link ID with each graph link ID |
| Duplicate subgraph UUIDs hid earlier definitions from validation | Index the first definition deterministically, canonicalize IDs and validate every definition object |
| UUID casing and hyphen variants caused false missing-definition findings | Normalize UUIDs before lookup and recursion checks |
| Nested subgraphs could not resolve sibling definitions in the same parent scope | Propagate parent/sibling definition scope; add an order-independent sibling-reference regression |
| Untrusted path/message text could emit ANSI and control characters | Escape C0/C1, Unicode format and line-separator characters in terminal output |
| Missing scan directories ignored JSON output files | Route the controlled directory error through the normal report writer |
| Measurement harness could deadlock on a full stderr pipe and queried Windows process memory after wait by PID | Redirect stderr to a temporary file and open a retained Windows process query handle before waiting |
| Build workflow used mutable external schema/image references and duplicated package-version literals | Pin CycloneDX 1.6.1 schema source and SHA-256, pin Ubuntu image digest, derive version from installed package metadata and validate archive cardinality |
| Documentation checker scanned inline-code links; docs had stale version/count/classification text | Ignore inline code spans during link checks, correct findings arithmetic and stale documentation, and rename the misleading warning-only golden fixture |

The ComfyUI sibling-definition case was checked against current upstream behavior: ComfyUI workflow traversal registers nested definitions before walking graph nodes, and the frontend issue record documents a sibling-definition ordering defect that was fixed upstream. The analyzer now indexes the full parent definition list before resolving references. See the [ComfyUI-Manager traversal](https://github.com/Comfy-Org/ComfyUI-Manager/blob/main/glob/manager_server.py) and [ComfyUI frontend issue #6391](https://github.com/Comfy-Org/ComfyUI_frontend/issues/6391).

Local verification on Python 3.14.9:
- Initial local run: 192 tests passed before the final integer-boundary regression; the final exact-head CI ran 193 tests successfully.
- Documentation/link checks passed for 21 Markdown files.
- compileall passed for source, tests and scripts.
- Synthetic performance benchmark passed its configured budgets: 100/5,000/20,000-node cases completed in 0.0026/0.1354/0.5361 seconds; large-case Python-traced peak allocation was 15.36 MiB.
- git diff --check passed.

These local checks do not substitute for the fresh cross-platform push/PR test, packaging and standalone CI workflows. The changed Windows process-measurement path and pinned Docker/schema workflow require those CI jobs before merge.

M10-A final owner disposition, M10-G independent human review and M10-J explicit owner acceptance remain open. **This hardening update does not mark M10 complete or authorise merge, tag, release publication or release-asset upload.**


## 12. Final post-audit exact-head CI and bundle verification — 2026-12-24

Verified source head: a581f6998cad3e821194f72b5206345635cea861f0ec1a244c09e1c08aebe7a1.

| Event | Workflow | Run | Result |
|---|---|---:|---|
| Push | Tests | 51628701179 | 6/6 passed |
| Push | Packaging validation | 51628701150 | 6/6 passed |
| Push | Standalone binaries | 51628701054 | 2/2 passed |
| PR merge result | Tests | 51628709413 | 6/6 passed |
| PR merge result | Packaging validation | 51628709405 | 6/6 passed |
| PR merge result | Standalone binaries | 51628709402 | 2/2 passed |

The exact-head test logs confirm 193 tests passed. The test matrix covered Ubuntu and Windows with Python 3.10, 3.12 and 3.14. Packaging validation passed on all six platform/version combinations. Both standalone targets passed on push and PR merge workflows, including the extended CLI smoke tests, CycloneDX schema validation and checksum checks.

The push-run standalone artifacts were downloaded and inspected:
- Windows x86-64 artifact 17786085399.
- Linux x86-64 / glibc 2.35 artifact 17785726040.

All eight files listed in each SHA256SUMS file matched. Both bundles include the executable, NodeMedic licence, Python and PyInstaller notices, CycloneDX SBOM, BUILD-INFO, PERFORMANCE record and README. Both SBOMs declare CycloneDX 1.6 and contain Python and the PyInstaller bootloader. Both BUILD-INFO files record the exact source head above, Python 3.14.11 and PyInstaller 6.22.3. The workflow validated both SBOMs against the pinned CycloneDX 1.6.1 schema and the extended standalone CLI contract passed on both operating systems.

**Technical implementation, test, packaging and standalone gates are verified for this candidate. M10-A owner disposition, M10-G independent human review and M10-J owner acceptance remain open; M10 is not accepted or complete.**


## 13. Supplemental source-audit corrections — 2026-12-24

A follow-up audit after the a581f699 verification identified and corrected additional edge cases:

- Parser resource accounting now traverses malformed non-array values under a `subgraphs` key, preventing nested data from bypassing the JSON-depth and aggregate-entry limits.
- Batch scanning now refuses to replace an existing report-output path when directory enumeration is incomplete, because an undiscovered input or hard-link alias cannot be ruled out. Partial scan results remain available on stdout.
- Standalone bundle validation now requires the executable and the documented licence, notice, SBOM, build-provenance, performance and README files; it rejects unsafe cross-platform checksum-manifest paths and still requires exact file-set/hash coverage.
- Standalone assembly now refuses a symlinked `dist` parent directory.

Regression tests were added for the parser-budget and incomplete-enumeration cases. The standalone smoke workflow exercises the stricter bundle checks.

**Exact-head verification:** Source head `098c2708432bc90ab457c5e5140b07212e0989cd0b85e723526429f0e173d94e`.

| Event | Workflow | Run | Result |
|---|---|---:|---|
| Push | Tests | [51651763620](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51651763620) | 6/6 passed |
| Push | Packaging validation | [51651763580](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51651763580) | 6/6 passed |
| Push | Standalone binaries | [51651763477](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51651763477) | 2/2 passed |
| Pull request | Tests | [51651767214](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51651767214) | 6/6 passed |
| Pull request | Packaging validation | [51651767375](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51651767375) | 6/6 passed |
| Pull request | Standalone binaries | [51651767052](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/51651767052) | 2/2 passed |

The push and PR test logs confirm **204 tests passed** on Python 3.10, 3.12 and 3.14 across Ubuntu and Windows. The parser malformed-`subgraphs` regression and incomplete-enumeration scanner regression passed in both sampled Python 3.14 logs. Packaging passed all six platform/version combinations. Both standalone targets passed the stricter bundle-manifest smoke validation, CycloneDX schema validation and platform-specific executable checks.

The push standalone artifacts were produced from the exact source head:
- Linux x86-64 / glibc 2.35: artifact `17795018007`, SHA-256 `375a26c54f534868d91118ebad2b2c41eb4fe8fdffe53257b4855de8160c4ad7`.
- Windows x86-64: artifact `17794597978`, SHA-256 `5b9dc4cb6b766ceba313ee77dfcd7a141b090e13b1d94273ec74794eebe03c82`.

These are workflow artifact archive digests; the standalone workflow also verified the internal SHA256SUMS manifest against every bundle file. This report does not claim a separate manual ZIP extraction/inspection of these newly generated artifacts.

**Gate status:** Technical CI for this follow-up candidate is verified. M10-A owner disposition, M10-G independent human review and M10-J explicit owner acceptance remain open; this report is not an acceptance sign-off.


## 14. Owner disposition gate update — 2026-12-24

The repository owner approved all 13 M10-A finding classifications and dispositions in full, including the stated limitations. The item-by-item owner decision is recorded in [M10 findings traceability](m10-findings-traceability.md#owner-disposition-approval--2026-12-24).

- **M10-A: APPROVED / CLOSED.** All 13 owner dispositions are approved.
- **M10-G: OPEN.** F-008 remains open pending independent human blind review of the synthetic corpus, expected results and implementation.
- **M10-J: OPEN.** Explicit overall M10 acceptance has not been given.
- **Merge/release: NOT AUTHORIZED.** PR #10 remains draft/unmerged; no merge, tag, release publication or release-asset upload is authorized.

This is an owner-disposition update, not an M10 acceptance sign-off. It does not change the validation evidence, expand v0.2 scope, remove limitations, or authorize redistribution of supplementary third-party workflow/model material.


## 15. Owner M10-G disposition — 2026-12-24

The repository owner approved replacing the independent human-review requirement with an owner-accepted evidence limitation for this v0.2 candidate. No suitably qualified independent reviewer is available. The blind review was not performed; maintainer-authored expected-result labels remain independently unverified.

- **M10-A: APPROVED / CLOSED.** All 13 owner dispositions are approved.
- **M10-G: CLOSED BY OWNER WAIVER — LIMITATION ACCEPTED.** The owner accepts the existing synthetic regression corpus, automated test evidence and supplementary validation as sufficient for the intended v0.2 scope. This is not independent review or independent validation.
- **M10-J: OPEN.** Explicit overall M10 acceptance has not been given.
- **Merge/release: NOT AUTHORIZED.** PR #10 remains draft/unmerged; no merge, tag, release publication or release-asset upload is authorized.

This disposition does not expand v0.2 claims or remove the report's stated limitations.