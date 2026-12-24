# M10 owner-supplied workflow provenance register

**Record date:** 2026-12-24
**Purpose:** Track provenance, version metadata, permission status and sanitisation review for the nine owner-supplied saved-UI workflows used as supplementary M10-B exploratory inputs.
**Evidence location:** `/home/crow/Documents/NodeMedic-validation/raw/` on the owner's workstation.
**Repository handling:** Raw workflow files are intentionally kept outside the NodeMedic repository and are not included in commits, pull requests, packages or releases.

## 1. Provenance and source status

The nine JSON files were supplied by the project owner for local validation. On 2026-12-24, the owner clarified that **seven workflows were taken from ComfyUI templates**, while **2xUpscale.json and txt2img.json were created manually by the owner using nodes**. This is owner-provided provenance information, not independently corroborated upstream-source metadata.

For the seven template-derived workflows, the exact template names, template-gallery/page URLs, original authors, acquisition/export dates, export operator, and whether the files were exported directly from a running ComfyUI instance have not been recorded. The phrase “ComfyUI templates” is therefore the known source category, not a sufficiently specific citation or licence record.

For `2xUpscale.json` and `txt2img.json`, the owner reports manual assembly from nodes. Record both as owner-authored/manual construction; no third-party template source was identified for either workflow. This does not independently establish the licence status of every node, custom-node implementation, model reference, or other embedded component.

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
| `txt2img.json` | Manually created by project owner from nodes (owner confirmation, 2026-12-24) | Owner reports manual construction; individual node/component provenance not separately audited | Not established |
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

The official [Comfy-Org/workflow_templates repository](https://github.com/Comfy-Org/workflow_templates) identifies itself as the source of official ComfyUI workflow templates and publishes an MIT licence. That repository-level licence permits redistribution of covered template material subject to retaining its notice and disclaimer. However, the seven supplied files have not all been matched to exact files/commits in that repository; one owner-reported template filename (`audio_ace_step_1_5_split_llm.json`) was not confirmed as an exact catalogue match in the earlier name comparison. Do not assume the repository licence covers a supplied file until its source identity is established.

No file-specific source citation or permission record was supplied for the seven ComfyUI template-derived workflows. For the manually assembled `2xUpscale.json` and `txt2img.json` workflows, the owner reports creating the graphs, but no separate review has established the licence status of referenced nodes, custom-node implementations, models, or embedded components.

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
- **Required before public reuse:** identify each of the seven exact template sources and authors; record the exact backend ComfyUI version/export provenance where possible; obtain and record applicable licence or explicit permission for the intended redistribution; review the components referenced by both manually assembled workflows; complete human sanitisation review; retain review date and reviewer identity; create separate sanitised copies only if public reuse is approved.

This register deliberately records unknowns as unknown. Do not replace an unknown with an inferred version, presumed licence, or assumed sanitisation result.


## 7. Owner clarification — 2026-12-24

The project owner clarified that seven of the nine workflows were taken from ComfyUI templates, and that `2xUpscale.json` and `txt2img.json` were manually created by the owner from nodes. The per-file table in Section 1 reflects this clarification. This does not identify the exact seven template entries, their authors, template URLs, export dates, backend ComfyUI version, or applicable licences. The owner-authored status of both manually assembled workflows is recorded as owner-reported; the licences and provenance of their individual node/custom-node/model components have not been separately audited. Permission and sanitisation conclusions in Sections 3 and 4 are unchanged.


## 8. Component licence review — 2026-12-24

This section records a limited public-source review prompted by the owner. It does not constitute legal advice or a complete component bill of materials.

### Real-ESRGAN source project and `RealESRGAN_x2.pth`

The [upstream `xinntao/Real-ESRGAN` repository](https://github.com/xinntao/Real-ESRGAN) publishes a [BSD 3-Clause licence](https://github.com/xinntao/Real-ESRGAN/blob/master/LICENSE). The licence permits redistribution of source and binary forms, subject to retaining the copyright notice, licence conditions and disclaimer, and not using contributor names for endorsement without permission. This establishes the licence of the upstream project repository; it must not automatically be treated as conclusive proof for every separately hosted checkpoint.

The supplied `2xUpscale.json` names `RealESRGAN_x2.pth` in an `UpscaleModelLoader` node. The matching filename is present in the separate [ai-forever/Real-ESRGAN Hugging Face repository](https://huggingface.co/ai-forever/Real-ESRGAN/blob/main/RealESRGAN_x2.pth). Its model card describes a model trained on a custom dataset and links to the [ai-forever GitHub implementation](https://github.com/ai-forever/Real-ESRGAN), whose [repository licence](https://github.com/ai-forever/Real-ESRGAN/blob/main/LICENSE) is BSD 3-Clause with Sberbank AI copyright. The ai-forever model card describes this as a model trained on a custom dataset, so it should not be assumed to be byte-identical to Xintao-hosted release weights. That is stronger project-level evidence that the checkpoint may be intended to follow the ai-forever project terms, but the Hugging Face checkpoint file page itself has no explicit licence field or attached licence statement. The file page reports SHA-256 `c830d067d54fc767b9543a8432f36d91bc2de313584e8bbfe4ac26a47339e899` and a size of approximately 67.1 MB. The inspected file page does not display an explicit licence declaration for the checkpoint, and the repository page does not itself establish that the exact checkpoint is covered by the upstream Xintao BSD-3-Clause grant.

A separate Hugging Face model card for a Real-ESRGAN x2 model also declares BSD-3-Clause, but its identity and bytes have not been proven to match the `ai-forever` checkpoint above. It is treated only as corroborative context, not as licence evidence for the exact supplied checkpoint.

**Disposition for `RealESRGAN_x2.pth`: both the original Xintao project and the separate ai-forever implementation repository publish BSD-3-Clause licences. The exact checkpoint is hosted by ai-forever and its model card points to the ai-forever implementation, so BSD-3-Clause is a credible likely project-level basis. However, the checkpoint page does not explicitly declare its licence or link a file-specific notice. Record status as `likely BSD-3-Clause — exact checkpoint coverage not independently confirmed`; do not describe the exact file as definitively licence-cleared until the rights holder or an authoritative asset-specific statement confirms coverage. If later cleared for redistribution, include the correct copyright notice and full BSD-3-Clause text for the applicable rights holder(s).**

The previously encountered SHA-256 `49fafd45f8fd7aa8d31ab2a22d14d91bc2de313584e8bbfe4ac26a47339e899` is associated with the distinct `RealESRGAN_x2plus.pth` asset, not the `RealESRGAN_x2.pth` filename used by this workflow. Do not substitute that digest or infer that the two model files are interchangeable.

### DreamShaper 8 checkpoint

The workflow names `DreamShaper_8_pruned.safetensors` in a `CheckpointLoaderSimple` node. The exact filename exists in the creator's `Lykon/DreamShaper` Hugging Face repository. Its file page identifies the creator as Lykon, records the rename from `DreamShaper8_pruned.safetensors`, gives commit `c6565f0`, file size 2.13 GB, and SHA-256 `879db523c30d3b9017143d56705015e15a2cb5628762c11d086fed9538abd7fd`. This is an exact filename/source match for the workflow reference, but the supplied local checkpoint bytes have not been hashed, so local-file identity is not independently confirmed.

The licence evidence is not consistent enough to assert a single definitive grant. The exact `Lykon/DreamShaper` repository metadata says `license: other`, and its README directs users to the creator's Civitai model page. A separate `Lykon/dreamshaper-8` Hugging Face repository declares `creativeml-openrail-m`, but it is a distinct repository and does not by itself establish that this exact file is governed by that metadata. The Civitai record for DreamShaper version 8 (model version ID 128713) reports the file name `DreamShaper8_pruned.safetensors`, AutoV2 hash prefix `879DB523C3`, and permission flags including `allowCommercialUse: Rent`, `allowDerivatives: true`, and `allowDifferentLicense: true`. The hash prefix corroborates the same model version, while the commercial-use flag is not an unrestricted commercial-use grant. The Civitai permission flags and terms must be interpreted from the creator's applicable model licence and current platform terms; do not convert `Rent` into blanket permission for unrestricted commercial use or redistribution.

**Disposition for `DreamShaper_8_pruned.safetensors`: exact upstream filename/source and upstream SHA-256 identified; local file hash not checked; licence is restricted/ambiguous at the exact repository metadata level (`other`) with Civitai version-8 flags indicating commercial use by `Rent`, not unrestricted. A separate OpenRAIL-M model card exists but is not treated as definitive evidence for this exact repo asset. Do not bundle or redistribute until the applicable creator licence and exact checkpoint terms are resolved.**

### Workflow-level consequence

Manual authorship of `2xUpscale.json` does not confer rights to redistribute its model files or third-party node implementations. The graph itself and each referenced model, custom node, extension, and embedded component require separate rights assessment. The same component-level rule applies to `txt2img.json` and the seven template-derived workflows. The official ComfyUI workflow-template repository's licence applies to that repository's material, not automatically to all external dependencies referenced by its templates.

**M10-G consequence:** component provenance/licensing remains an open evidence item. The Real-ESRGAN project licence is permissive, but the exact checkpoint used in this corpus is not yet cleared. Keep all nine raw workflows outside the repository and do not include model binaries in NodeMedic distributions.


## 9. Expanded model and custom-node dependency review — 2026-12-24

The following inventory was derived by parsing the nine unchanged raw workflow JSON files, including model names and model-source URLs embedded in `MarkdownNote` widgets and subgraph widget values. Public model cards and upstream project pages were checked on 2026-12-24. A repository-level or model-card licence is evidence for the listed repository's covered material; it is not a substitute for matching the exact local bytes, pinned revision, upstream rights, and any inherited/base-model terms.

### 9.1 Workflow dependency matrix

| Workflow | Referenced model assets / sources found in the graph | Public licence evidence | Disposition for redistribution |
|---|---|---|---|
| `2xUpscale.json` | `RealESRGAN_x2.pth` from `ai-forever/Real-ESRGAN`; `DreamShaper_8_pruned.safetensors` from Lykon's DreamShaper | ai-forever implementation repository BSD-3-Clause; exact checkpoint page lacks explicit licence. DreamShaper exact repository metadata is `other`; Civitai version 8 records commercial use `Rent`, derivatives allowed and different licence allowed. | Real-ESRGAN: likely BSD-3-Clause, exact checkpoint coverage unconfirmed. DreamShaper: restricted/ambiguous; not cleared. See Section 8. |
| `txt2img.json` | `DreamShaper_8_pruned.safetensors` | Same DreamShaper evidence as above. | Not cleared pending exact licence interpretation and local hash match. |
| `3d_ultratex_texture_3d_model.json` | FLUX.2 Klein 9B base/int8; UltraTex distillation, albedo and metallic/roughness LoRAs; UltraTex empty-prompt embedding and VAE; `birefnet.safetensors` | Comfy-Org UltraTex model card declares `flux-non-commercial-license` and names FLUX.2 Klein 9B as base. BFL lists FLUX.2 Klein 9B under FLUX Non-Commercial License. Comfy-Org BiRefNet model card declares MIT. UltraTex source code repository declares MIT, but that code licence does not override model-weight terms. | **Non-commercial restriction applies to the FLUX.2 Klein 9B base/UltraTex repackaged assets.** Do not treat as commercially distributable. BiRefNet is MIT at repository/model-card level, subject to exact file provenance. |
| `audio_ace_step_1_5_split_llm.json` | `acestep_v1.5_turbo.safetensors`; `qwen_0.6b_ace15.safetensors`; `qwen_4b_ace15.safetensors`; `ace_1.5_vae.safetensors` | Comfy-Org ACE-Step 1.5 repackaged model card declares Apache-2.0 and identifies `ACE-Step/Ace-Step1.5` as original repository. The ACE-Music upstream model repository separately declares MIT. | Permissive repository-level evidence, but confirm the precise model files/revision and any Qwen component licence notices before redistribution. |
| `image_flux.1_fill_dev_OneReward.json` | FLUX.1 Fill Dev OneReward transformer; object-removal LoRA; CLIP-L, T5-XXL and AE components named in embedded setup notes | BFL explicitly lists FLUX.1 Fill Dev under the FLUX.1-dev Non-Commercial License. Comfy-Org OneReward repackaged repository declares CC-BY-NC-4.0 and identifies `yichengup/flux.1-fill-dev-OneReward` as original fine-tune. | **Non-commercial restriction confirmed for FLUX.1 Fill Dev; CC-BY-NC-4.0 also applies as declared by the OneReward repackaged model card.** Do not distribute as unrestricted or use commercially without appropriate separate permission. Encoder/VAE exact origins require further file-level verification. |
| `image_qwen_image_controlnet_patch.json` | Qwen Image FP8 diffusion model; Qwen 2.5 VL 7B text encoder; Qwen Image Canny DiffSynth ControlNet patch; Qwen Image Lightning LoRA; Qwen Image VAE | Comfy-Org Qwen-Image repackaged repository declares Apache-2.0 and names Qwen/Qwen-Image as upstream. Comfy-Org Qwen Image DiffSynth ControlNets declares Apache-2.0 and identifies DiffSynth-Studio sources. LightX2V Qwen-Image-Lightning declares Apache-2.0. Qwen2.5-VL-7B declares Apache-2.0. | Apache-2.0 repository/model-card evidence for identified sources. Check exact local hashes, revision and included licence notices before redistribution. |
| `image_qwen_image_edit.json` | Qwen Image Edit FP8 diffusion model; Qwen 2.5 VL 7B text encoder; Qwen Image Edit Lightning LoRA; Qwen Image VAE | Qwen Image / Edit model cards and Comfy-Org Qwen repackaged repository declare Apache-2.0; LightX2V Qwen Image Lightning declares Apache-2.0. | Permissive repository-level evidence; exact asset hashes/revisions and required notices still need to be recorded. |
| `image_z_image_turbo.json` | Z-Image Turbo BF16 diffusion model; Qwen3 4B text encoder; AE VAE | Comfy-Org Z-Image Turbo model card declares Apache-2.0. The text encoder and VAE are named by the embedded Comfy-Org model setup notes; exact local source revisions were not verified in this pass. | Diffusion model has Apache-2.0 repository-level evidence. Text encoder/VAE require separate exact-source and licence record before the workflow's full dependency set can be cleared. |
| `video_wan2_2_5B_ti2v.json` | Wan 2.2 TI2V 5B diffusion model; Wan 2.2 VAE; UMT5-XXL text encoder | Wan-AI Wan2.2 model repository declares Apache-2.0. Google UMT5-XXL model card declares Apache-2.0. | Permissive repository-level evidence; exact repackaged checkpoint file identities/hashes and VAE source/revision still need verification. |

### 9.2 Material licence findings

1. **Non-commercial assets are present in the supplied corpus.** The UltraTex workflow uses FLUX.2 Klein 9B. BFL's official model matrix explicitly assigns FLUX.2 Klein 9B the FLUX Non-Commercial License; the 4B Apache-2.0 terms must not be confused with the 9B model used here. The OneReward workflow uses a FLUX.1 Fill Dev derivative, whose base is explicitly non-commercial, and the Comfy-Org OneReward repackaged repository declares CC-BY-NC-4.0. These are concrete reasons not to label the complete corpus unrestricted for commercial redistribution.

2. **DreamShaper is not proven to be OpenRAIL-M solely by the separate `Lykon/dreamshaper-8` model card.** The exact `Lykon/DreamShaper` file page has `license: other`, links to Civitai, and its version-8 Civitai record carries a `Rent` commercial-use flag. The exact source filename and upstream SHA-256 are identified in Section 8, but local hash and applicable full licence text still need verification.

3. **Apache-2.0 and MIT model cards are useful, but not a universal pass.** Qwen, Qwen ControlNet, Qwen Lightning, Z-Image Turbo, ACE-Step Comfy-Org repackaged files, Wan2.2, UMT5 and BiRefNet have permissive public repository/model-card evidence. Before redistribution, capture exact model revisions and file hashes, preserve all copyright/licence notices, and verify that upstream and third-party components are actually covered by the declared licence.

4. **Workflow graph and custom-node code have separate licences.** `2xUpscale.json` uses `UltimateSDUpscale`. The official `ssitu/ComfyUI_UltimateSDUpscale` repository declares GPL-3.0. The UltraTex graph contains a number of 3D/texture node types consistent with ComfyUI 3D functionality; the ComfyUI-3D-Pack repository declares MIT, but the raw JSON does not pin the installed node pack, commit, or exact implementation for each node. `GeminiNodeV2`, `RegexExtract`, `PreviewAny`, `SaveAudioAdvanced`, and other non-core/UUID subgraph nodes have not been authoritatively mapped to a specific package and commit in this review. Do not assume their licences.

5. **Template repository MIT does not supersede component licences.** Even if the seven template-derived JSON files are matched to the MIT-licensed Comfy-Org workflow_templates repository, the licence of a workflow file does not relicense the model weights, LoRAs, custom-node implementations, or external assets that the workflow references.

### 9.3 Required evidence to close component licensing

- Compute SHA-256 for every locally referenced model file and compare it with the upstream file hash where published; otherwise retain source revision and download provenance as unverified.
- Pin each model repository to an immutable commit/revision and save its licence text and model-card metadata with the audit evidence.
- Resolve DreamShaper's Civitai version-8 licence in full with the model author/platform terms; do not infer an unrestricted commercial or redistribution right from the `Rent` flag.
- Obtain explicit asset-level licence confirmation for `RealESRGAN_x2.pth` if redistribution is contemplated.
- Identify each non-core node package and exact commit from the originating ComfyUI environment; archive the package licence and notices.
- Verify any upstream base-model restrictions inherited by fine-tuned/quantized/repackaged weights.
- Keep model binaries and raw workflows out of NodeMedic packages/release assets unless and until the above evidence is complete and the intended distribution is permitted.

**Overall corpus disposition:** `NOT CLEARED FOR PUBLIC REDISTRIBUTION OR COMMERCIAL BUNDLING`. Some model repositories publish permissive MIT/Apache-2.0 terms, but the corpus also contains clearly non-commercial FLUX assets and a CC-BY-NC-4.0 OneReward derivative, plus DreamShaper and Real-ESRGAN checkpoint-level questions and unpinned custom-node dependencies. M10-G remains open.
