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

The nine owner-supplied exploratory workflow files now have a per-file provenance register in [M10 workflow provenance](m10-workflow-provenance.md). It records the available `frontendVersion` metadata (not backend ComfyUI versions), workflow format version, file sizes and SHA-256 hashes, and the current permission/sanitisation assessment. Seven workflows are owner-reported as ComfyUI templates; `2xUpscale.json` and `txt2img.json` are owner-reported as manually assembled. Exact template source/author, export date, backend ComfyUI version and redistribution permission remain unverified. A preliminary pattern scan is not a sanitisation certification. The raw files remain outside this repository.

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

## 8. Owner-supplied exploratory workflow corpus — 2026-12-24

Nine saved workflow JSON files supplied by the owner were checked locally as read-only inputs. The raw files and generated reports remain outside the NodeMedic repository; no third-party workflow contents were copied into this repository.

**Provenance limitation:** The upstream source, exact ComfyUI export version for each file, redistribution permission and sanitisation status have not been independently documented. These results are exploratory supplementary evidence, not permission-cleared M10-G acceptance evidence. No independent expected-result reviewer has assessed the diagnostics. A clean NodeMedic report is an analyzer result, not a ground-truth label.

### Corpus results

| Workflow | File size | Root nodes / links | Subgraph definitions | Subgraph nodes / links | Final CLI exit |
|---|---:|---:|---:|---:|---:|
| `2xUpscale.json` | 6,874 B | 6 / 8 | 0 | 0 / 0 | 0 |
| `3d_ultratex_texture_3d_model.json` | 51,099 B | 35 / 57 | 1 | 2 / 4 | 0 |
| `audio_ace_step_1_5_split_llm.json` | 36,821 B | 7 / 6 | 1 | 11 / 30 | 0 |
| `image_flux.1_fill_dev_OneReward.json` | 45,137 B | 8 / 6 | 2 | 24 / 54 | 0 |
| `image_qwen_image_controlnet_patch.json` | 23,146 B | 20 / 20 | 0 | 0 / 0 | 0 |
| `image_qwen_image_edit.json` | 32,672 B | 6 / 3 | 1 | 20 / 36 | 0 |
| `image_z_image_turbo.json` | 17,294 B | 3 / 1 | 1 | 9 / 18 | 0 |
| `txt2img.json` | 8,252 B | 7 / 9 | 0 | 0 / 0 | 0 |
| `video_wan2_2_5B_ti2v.json` | 15,939 B | 13 / 13 | 0 | 0 / 0 | 0 |

The initial batch analysis on base commit `51698c9d43b45add5d4bef7019e1c64abc7501c5f6d39721378d4ebe03ffa633` returned 362 diagnostics (142 errors and 220 warnings) across five workflows. Inspection showed that root graph links were six-element arrays, while the subgraph definitions in those five workflows stored links as objects with `id`, `origin_id`, `origin_slot`, `target_id`, `target_slot` and `type` fields. The analyzer only accepted array-form links in subgraphs, so these valid-looking object records were incorrectly classified as malformed and caused cascading NM305 warnings.

A local, uncommitted correction was made to normalize the object representation for subgraph validation while retaining six-element arrays for root-graph links. Object-form links remain rejected in the root graph. Regression tests cover valid object links, malformed object links and rejection of object links in the root graph. After the correction:

- All nine individual `check --format json` invocations returned exit code 0.
- The batch scan returned exit code 0: 9 clean files, 0 errors, 0 warnings and 0 input failures.
- Individual reports matched the corresponding batch-report entries.
- All nine original SHA-256 hashes matched the pre-test baseline; source files were not modified.
- Full test suite: 176 passed on Python 3.14.4.
- Documentation checks: 20 Markdown files passed.
- `git diff --check` and Python compile checks passed.

### Local performance observations

The parser-plus-engine measurements for these files ranged from 0.0011 to 0.0075 seconds per workflow in this environment. `tracemalloc` reported a 10.13 MiB peak for each run; this includes Python-traced allocations only and is not process RSS. These small files are not a representative upper-bound performance benchmark.

The separate synthetic benchmark passed its configured budgets: the 20,000-node case completed in 0.552 seconds with 15.36 MiB Python-traced peak (limits: 15 seconds and 128 MiB). Synthetic measurements do not replace real-export performance evidence.

### Reproducibility and disposition

- Base commit: `51698c9d43b45add5d4bef7019e1c64abc7501c5f6d39721378d4ebe03ffa633`.
- Working tree contains uncommitted changes to `src/nodemedic/engine.py`, `tests/test_engine.py` and this compatibility/validation documentation.
- The detailed per-file hashes, measurements, individual JSON reports and batch JSON reports are stored in the owner's local validation results directory, outside the repository.
- Exact-head GitHub CI has not been run against this local patch. No PR update, commit, push, merge or release action is implied by these local tests.
- Independent expected-result review, provenance/licensing clearance, owner disposition and explicit M10 acceptance remain pending.
- These are static-analysis checks. They do not establish workflow runtime compatibility, custom-node correctness or model availability.


## 9. Exact-head CI and provenance update — 2026-12-24

This addendum supersedes the earlier Section 4 statement that exact-head CI was pending for the local correction. It records CI for the committed and pushed correction at:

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

The test matrix passed compilation, unit tests, CLI verification, Markdown/link checks and synthetic performance regression benchmarks. Packaging validation built wheel and sdist artifacts, checked metadata, inspected package contents, and installed/smoke-tested both distributions in clean environments. Standalone jobs built Windows and Linux executables, assembled notices/SBOM/provenance/checksums, validated the CycloneDX 1.6 SBOM schema, verified checksums and completed the platform-specific smoke tests, including the Linux network-disabled container test.

CI success verifies the workflow steps on this exact source commit. It does not itself complete a manual review of uploaded artifact contents, binary performance values, or release suitability. GitHub emitted non-failing Node.js 20 deprecation annotations for setup-python and upload-artifact actions (the runner forced Node.js 24).

### Current provenance and acceptance disposition

See [M10 workflow provenance register](m10-workflow-provenance.md) for the nine owner-supplied exploratory workflows. Their saved-workflow format and recorded frontend metadata are captured, but the backend ComfyUI version, original source/author, acquisition/export date and redistribution permissions remain unverified. Preliminary pattern scanning is not a complete sanitisation certification. The files remain outside the repository and are not cleared for redistribution.

The nine clean static-analysis results remain exploratory supplementary evidence only. No independent expected-result reviewer has established TP/TN/FP/FN/indeterminate labels. M10-G and M10-J remain open. M10-A final disposition reconciliation and M10-I artifact/release evidence review also remain open. **M10 is not accepted, PR #10 has not been merged, and no release or release assets have been published.**


## 10. Owner clarification on workflow sources — 2026-12-24

The owner clarified that seven of the nine exploratory workflows were taken from ComfyUI templates; `2xUpscale.json` and `txt2img.json` were manually created by the owner from nodes. The per-file source register in [M10 workflow provenance](m10-workflow-provenance.md) has been updated. Exact template identities, authors, source URLs, export dates, backend ComfyUI version and redistribution terms remain unverified. Manual construction of either workflow does not establish the licensing status of referenced nodes, custom-node implementations or models. The provenance register records both the upstream Xintao Real-ESRGAN and ai-forever implementation repositories as BSD-3-Clause. The exact `RealESRGAN_x2.pth` checkpoint referenced by `2xUpscale.json` is hosted by ai-forever and is likely intended to follow that project-level licence, but its individual file page does not declare a licence; exact checkpoint coverage is therefore not independently confirmed. The exact-file identity/licence match for `DreamShaper_8_pruned.safetensors` also remains unresolved. The official Comfy-Org workflow-template repository is MIT-licensed, but exact file/commit matches for all seven supplied template-derived workflows remain outstanding. The nine workflows remain supplementary exploratory evidence only and are not cleared for redistribution.


### Expanded model-dependency licensing review — 2026-12-24

The nine raw workflows were parsed for model filenames, source URLs embedded in notes/subgraphs, and node classes. Public model-card evidence shows that the corpus is not uniformly unrestricted: the UltraTex workflow uses FLUX.2 Klein 9B under the FLUX Non-Commercial License; the OneReward workflow uses FLUX.1 Fill Dev (FLUX.1-dev Non-Commercial License) and a Comfy-Org repackaged OneReward model card declaring CC-BY-NC-4.0. The exact DreamShaper 8 filename is present in Lykon's official Hugging Face repository, but that repository says `license: other`; its Civitai version-8 record reports commercial use as `Rent`, so it is not cleared as unrestricted. The exact `RealESRGAN_x2.pth` checkpoint remains likely BSD-3-Clause based on the linked ai-forever implementation repository, but its file page has no explicit licence field.

Other identified dependencies have permissive repository/model-card declarations including Apache-2.0 or MIT (Qwen Image and ControlNets, Qwen Image Lightning, ACE-Step Comfy-Org repackaged model, Wan2.2, UMT5-XXL, Z-Image Turbo and BiRefNet). These are repository-level leads, not proof of exact local binary hashes or pinned revisions. `UltimateSDUpscale`'s official custom-node repository declares GPL-3.0; other non-core node classes still need exact package/commit mapping. See [M10 workflow provenance register](m10-workflow-provenance.md), Sections 8–9, for source links and per-workflow details.

**Disposition:** the corpus is not cleared for public redistribution or commercial bundling. Keep raw workflows and model binaries outside the repository; M10-G remains open.
