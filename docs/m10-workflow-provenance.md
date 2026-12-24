# M10 owner-supplied workflow provenance register

**Record date:** 2026-12-24
**Purpose:** Track provenance, version metadata, permission status and sanitisation review for the nine owner-supplied saved-UI workflows used as supplementary M10-B exploratory inputs.
**Evidence location:** `/home/crow/Documents/NodeMedic-validation/raw/` on the owner's workstation.
**Repository handling:** Raw workflow files are intentionally kept outside the NodeMedic repository and are not included in commits, pull requests, packages or releases.

## 1. Provenance and source status

The nine JSON files were supplied by the project owner for local validation. On 2026-12-24, the owner clarified that **eight workflows were taken from ComfyUI templates**, while **2xUpscale.json was created manually by the owner using nodes**. This is owner-provided provenance information, not independently corroborated upstream-source metadata.

For the eight template-derived workflows, the exact template names, template-gallery/page URLs, original authors, acquisition/export dates, export operator, and whether the files were exported directly from a running ComfyUI instance have not been recorded. The phrase “ComfyUI templates” is therefore the known source category, not a sufficiently specific citation or licence record.

For 2xUpscale.json, the owner reports manual assembly from nodes. Record this as owner-authored/manual construction; no third-party template source was identified. This does not independently establish the licence status of every node, custom-node implementation, model reference, or other embedded component.

These files remain exploratory supplementary evidence. The template-derived files are not treated as independently sourced, permission-cleared corpus material.

| Workflow file | Immediate source | Original author/upstream source | Acquisition/export date |
|---|---|---|---|
| `2xUpscale.json` | Manually created by project owner from nodes (owner confirmation, 2026-12-24) | Owner reports manual construction; individual node/component provenance not separately audited | Not established |
| `3d_ultratex_texture_3d_model.json` | ComfyUI template (owner confirmation, 2026-12-24) | Exact template/source URL and original author not established | Not established |
| `audio_ace_step_1_5_split_llm.json` | ComfyUI template (owner confirmation, 2026-12-24) | Exact template/source URL and original author not established | Not established |
| `image_flux.1_fill_dev_OneReward.json` | ComfyUI template (owner confirmation, 2026-12-24) | Exact template/source URL and original author not established | Not established |
| `image_qwen_image_controlnet_patch.json` | ComfyUI template (owner confirmation, 2026-12-24) | Exact template/source URL and original author not established | Not established |
| `image_qwen_image_edit.json` | ComfyUI template (owner confirmation, 2026-12-24) | Exact template/source URL and original author not established | Not established |
| `image_z_image_turbo.json` | ComfyUI template (owner confirmation, 2026-12-24) | Exact template/source URL and original author not established | Not established |
| `txt2img.json` | ComfyUI template (owner confirmation, 2026-12-24) | Exact template/source URL and original author not established | Not established |
| `video_wan2_2_5B_ti2v.json` | ComfyUI template (owner confirmation, 2026-12-24) | Exact template/source URL and original author not established | Not established |

## 2. ComfyUI serialization and version metadata

Every file declares top-level `version: 0.4`. This is saved-workflow format metadata; it is not evidence of the ComfyUI backend release.

The `extra.frontendVersion` values below are present in the JSON and are recorded verbatim. They identify frontend-version metadata only. They must not be represented as verified ComfyUI backend versions.

| Workflow file | Workflow format | Recorded `frontendVersion` | Backend ComfyUI version |
|---|---:|---|---|
| `2xUpscale.json` | 0.4 | Not present | Not established |
| `3d_ultratex_texture_3d_model.json` | 0.4 | 1.59.6 | Not established |
| `audio_ace_step_1_5_split_llm.json` | 0.4 | 1.51.9 | Not established |
| `image_flux.1_fill_dev_OneReward.json` | 0.4 | 1.41.13 | Not established |
| `image_qwen_image_controlnet_patch.json` | 0.4 | 1.27.10 | Not established |
| `image_qwen_image_edit.json` | 0.4 | 1.41.16 | Not established |
| `image_z_image_turbo.json` | 0.4 | 1.42.15 | Not established |
| `txt2img.json` | 0.4 | Not present | Not established |
| `video_wan2_2_5B_ti2v.json` | 0.4 | 1.27.10 | Not established |

## 3. Permission and redistribution status

No written permission, licence statement, author grant, source-repository licence, or redistribution terms were supplied or independently verified for the eight ComfyUI template-derived workflows. For the manually assembled 2xUpscale workflow, the owner reports creating the graph, but no separate review has established the licence status of referenced nodes, custom-node implementations, models, or embedded components.

**Status: NOT CLEARED FOR REDISTRIBUTION.**

The files are used only as owner-supplied local exploratory inputs. Do not copy them into the public repository, test fixtures, documentation examples, GitHub issue/PR attachments, release assets, package distributions, or other public artifacts unless the original source and applicable licence/permission are established and the permission explicitly covers the intended use. The fact that a workflow was supplied to the project does not establish copyright ownership or redistribution rights.

Permission status must be updated per file when its original source and licence/explicit permission are available. If the owner confirms they authored a file, record that confirmation with date and scope; do not infer it from possession.

## 4. Sanitisation review

A preliminary automated static scan was run against the nine raw JSON files on 2026-12-24. The scan looked for common patterns associated with local absolute paths, Windows paths and email addresses, and flagged credential-related field names for inspection. It did not run a dedicated high-entropy/API-token value detector or a complete human review of every string value.

**Observed scan result:** no matches for email addresses, Unix-style absolute local paths or Windows absolute paths were reported. URL-bearing values were present in model metadata and text-widget fields. The credential-keyword heuristic matched ordinary node/widget identifiers such as token-count settings; those matches are not evidence of embedded credentials. Because no dedicated secret-value scan or complete manual review was performed, this scan makes no claim that credential values or other secrets are absent.

**Status: PARTIALLY ASSESSED — NOT CERTIFIED SANITISED.**

A pattern scan cannot establish that a workflow contains no personal data, private prompts, proprietary content, internal hostnames, unique identifiers, sensitive model references, or other confidential information. URL values and text-widget content have not received a complete human content review in this register. The raw files must remain local and must not be published until a human review has been completed and recorded. Do not modify the raw files in place; perform any future sanitisation on separate working copies and retain hashes of both the originals and sanitised derivatives.

## 5. Integrity and handling

SHA-256 hashes below identify the exact raw files scanned and tested. They are integrity identifiers, not provenance or licensing evidence.

| Workflow file | Size (bytes) | SHA-256 |
|---|---:|---|
| `2xUpscale.json` | 6874 | `17bf0c364565d3cbfdc9db495148c0d7745431f2d80788f350939f36c27a8fbb` |
| `3d_ultratex_texture_3d_model.json` | 51099 | `d7781cb0abf98156adfd3c677d3b472bd597e973d6f329e55d8a960edaef6f50` |
| `audio_ace_step_1_5_split_llm.json` | 36821 | `83cc5969d55f070a5ad31f0ea4aa3b52d817ef271418491e7792a3489241e750` |
| `image_flux.1_fill_dev_OneReward.json` | 45137 | `8510c35905a7521673a0592df403d12cd5b4e8d7dbdef16564feed012beea187` |
| `image_qwen_image_controlnet_patch.json` | 23146 | `f6b3ec3e50f4c5f21d4747de61772f0cc2e45d56854f69d5a1bc46117e38e727` |
| `image_qwen_image_edit.json` | 32672 | `50e5c1da5334bcebe03de438842b46e31f719585a72d10b3a83188e7a5425058` |
| `image_z_image_turbo.json` | 17294 | `72c512da0d9d678eadebd77140ffa12c6f0a68bd48dda441f3eef0a02d2c5562` |
| `txt2img.json` | 8252 | `81db0823ecf6295b4dc1ef38f39a98d87db22f8f479fd9866187673b91450d03` |
| `video_wan2_2_5B_ti2v.json` | 15939 | `49c1ae46c7eaaaad420a3f5fef088c8bae37653607499dc96394451ea265ee25` |

The original workflow files were hash-checked before and after the local scan/test process and were unchanged. No raw workflow files are added to this repository by this change.

## 6. Evidence classification and remaining actions

- **Established:** nine owner-supplied JSON files; saved-workflow format value; recorded frontend-version metadata where present; file sizes and SHA-256 hashes; preliminary static scan outcome; raw files remained outside the repository.
- **Not established:** original authorship/upstream source; export/acquisition date; ComfyUI backend release; licence/redistribution permission; complete sanitisation; independent expected-result labels.
- **Acceptance treatment:** supplementary exploratory evidence only. It does not satisfy the permission-cleared real-world corpus requirement for M10-G and does not establish analyzer accuracy or runtime compatibility.
- **Required before public reuse:** identify each of the eight exact template sources and authors; record the exact backend ComfyUI version/export provenance where possible; obtain and record applicable licence or explicit permission for the intended redistribution; review the components referenced by the manually assembled 2xUpscale workflow; complete human sanitisation review; retain review date and reviewer identity; create separate sanitised copies only if public reuse is approved.

This register deliberately records unknowns as unknown. Do not replace an unknown with an inferred version, presumed licence, or assumed sanitisation result.


## 7. Owner clarification — 2026-12-24

The project owner clarified that eight of the nine workflows were taken from ComfyUI templates, and that \`2xUpscale.json\` was manually created by the owner from nodes. The per-file table in Section 1 reflects this clarification. This narrows the immediate-source description but does not identify the exact eight template entries, their authors, template URLs, export dates, backend ComfyUI version, or applicable licences. The owner-authored status of \`2xUpscale.json\` is recorded as owner-reported; the licences and provenance of its individual node/custom-node/model components have not been separately audited. Permission and sanitisation conclusions in Sections 3 and 4 are unchanged.
