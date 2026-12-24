# NodeMedic v0.2.0 — Draft Release Notes

**Status: Draft — not approved for publication.**

**Candidate:** M10 / v0.2.0
**Status:** Draft for review; exact-head CI, independent human validation and owner approval remain required.

## Highlights

- Improved static validation and format detection for saved ComfyUI UI workflow JSON.
- Added bounded input reads and explicit JSON, graph, subgraph and analysis-time resource limits.
- Improved filesystem safety for recursive directory scans and report output.
- Preserved selected v0.1 JSON report fields and diagnostic meanings, with an additive workflow-format field.
- Added standalone Windows x86-64 and Linux x86-64 binary build pipelines for offline use.
- Added licence notices, CycloneDX SBOM, checksums, build provenance and binary performance measurements.

## Compatibility

- Primary input remains saved ComfyUI UI workflow JSON.
- API prompt JSON remains unsupported and is deferred to v0.3. API-shaped input is heuristically classified and rejected with the controlled input error.
- Existing JSON report fields and diagnostic meanings are retained for the selected golden compatibility cases; `format` is additive.
- The v0.2 test matrix targets Python 3.10, 3.12 and 3.14 on Windows and Ubuntu.
- Standalone targets are Windows x86-64 and Ubuntu 22.04/Linux x86-64 (glibc 2.35 baseline).

## Security and privacy

- Analysis remains local, offline and read-only with respect to workflow inputs.
- No ComfyUI, models, checkpoints or custom nodes are bundled.
- No workflow execution, custom-node imports, automatic repair, telemetry or workflow uploads.
- Parser and analyzer resource limits are enforced; see [security review](m10-security-review.md).

## Deferred to v0.3

API prompt JSON analysis, NM501 metadata diagnostics, macOS binaries, installed/custom-node inventory, external metadata, dependency/environment management, model/checkpoint dependency extraction, model path/portability checks, automatic workflow repair, runtime execution, custom-node testing, bundling ComfyUI/models/custom nodes, telemetry/hosted analysis/uploads and PyPI publication are not v0.2 features.

## Known limitations

- Compatibility evidence is bounded by synthetic fixtures and supplementary external workflow sample visual-open checks; no universal ComfyUI-version guarantee or accuracy rate is claimed.
- Static analysis does not establish runtime compatibility with custom nodes, models or environment-specific dependencies.
- Linux binary compatibility is limited to the declared Ubuntu 22.04/glibc 2.35 baseline; macOS, ARM64 and musl-based Linux are not supported by this candidate. PyInstaller one-file mode also requires an execution-enabled temporary extraction location; Linux `noexec` temporary mounts are incompatible unless an alternate temporary directory is configured.
- Windows antivirus reputation and code signing are not guaranteed.
- Independent human validation remains pending.

## Installation and verification

Installation instructions will be finalised after exact-head binary builds and checksums are verified. Official distribution remains GitHub Releases only. Do not treat CI artifacts or this draft as a published release.

See the [support matrix](m10-support-matrix.md), [binary distribution record](m10-binary-distribution.md), [validation report](m10-validation-report.md), and [release checklist](m10-release-checklist.md).
