# NodeMedic — Technical Design and Implementation Plan

**Repository:** BlackKiteLabsHQ/nodemedic
**Target release:** v0.1.0
**Status:** M1-M6 implementation and validation complete; PR #6 merged; tag `v0.1.0` and the published GitHub Release point to the final squash merge commit `b1a036d57fe0aa0774f91a8c84a0d442840521f43196c6687efd3c127bca6980`. M7-M9 are complete. M10 v0.2 implementation has started on `feature/m10-v0.2-planning`; it is not accepted or release-ready. See [docs/roadmap.md](docs/roadmap.md), [docs/m10-plan.md](docs/m10-plan.md), and the [M10 acceptance audit](docs/m10-acceptance-audit.md).
**Language:** Python 3.10+
**Primary input:** ComfyUI saved UI workflow JSON
**Operating model:** Local, offline, read-only static analysis

---

## Release scope note — v0.2 and v0.3

The active v0.2 scope is defined by [docs/m10-plan.md](docs/m10-plan.md). It is limited to corrective analysis, saved ComfyUI UI workflow compatibility, JSON/diagnostic contract stability, parser/security resilience, standalone Windows/Linux binaries, and the evidence required to support release claims.

API prompt JSON analysis, NM501 metadata diagnostics, macOS binaries, installed-environment inventory, external metadata services, dependency/environment management, workflow repair, runtime execution/custom-node testing, bundling ComfyUI/models/custom nodes, telemetry/hosted analysis/uploads, and PyPI publication are deferred to the v0.3 candidate backlog in [docs/roadmap.md](docs/roadmap.md). These are not v0.2 implementation tasks or commitments to ship in v0.3. The v0.1 design history below remains historical and should not be read as the current v0.2 scope.

---

## 1. Product definition

NodeMedic is a static diagnostic tool for ComfyUI workflow files. It analyses saved workflow JSON without launching ComfyUI, loading models, importing custom-node code, or executing workflows.

Its purpose is to identify structural problems, broken graph references, incomplete subgraph definitions, and other detectable workflow issues before a user attempts to execute or share a workflow.

### Design principles

- Local-first and offline.
- Read-only: never modify source workflow files.
- No GPU or running ComfyUI requirement.
- No network access in the analysis path.
- No automatic installation, repair, or model downloads.
- Tolerant of schema evolution and unknown fields.
- Stable, actionable diagnostics.
- Minimal dependencies and straightforward installation.

### Non-goals for v0.1

- Workflow execution or runtime validation.
- Automatic workflow repair.
- Installing or updating custom nodes.
- Downloading or verifying model assets.
- Guaranteeing compatibility with a particular ComfyUI installation.
- API prompt JSON analysis.
- Remote workflow uploads or hosted analysis.
- HTML reports.
- Environment discovery or installed-node inventory.

A successful static check does not guarantee that a workflow will execute. Runtime compatibility, custom-node behavior, model availability, and environment-specific issues may require validation inside ComfyUI.

---

## 2. Technical decisions

| Area | Decision |
|---|---|
| Language | Python |
| Minimum Python version | 3.10 |
| Dependencies | Python standard library initially |
| Packaging | pyproject.toml |
| CLI | argparse |
| JSON parsing | json |
| Input format | Saved ComfyUI UI workflow JSON |
| Subgraphs | Recursive support in v0.1 |
| Reports | Terminal and JSON |
| Platforms | Linux and Windows |
| Network access | None |
| Source files | Read-only |

The implementation should remain portable and avoid dependencies that make installation or maintenance difficult.

### Input format boundary

NodeMedic v0.1 analyses the saved UI workflow format, not the execution-oriented API prompt format.

These formats are not interchangeable:

- UI workflow JSON represents the editable graph, node positions, connections, widgets, and workflow definitions.
- API prompt JSON represents an execution-oriented collection of nodes and inputs.

The parser must not silently interpret API prompt JSON as a UI workflow. Unsupported or recognisably different input should produce a clear diagnostic or input error.

---

## 3. Architecture

Use a layered architecture:

1. **CLI:** commands, arguments, output selection, and exit codes.
2. **Parser:** JSON loading and extraction of workflow structures.
3. **Models:** normalized internal representations while retaining source context.
4. **Diagnostic engine:** independent validation rules.
5. **Reporters:** terminal and JSON serialization.

### Proposed project structure

```text
nodemedic/
├── README.md
├── PLAN.md
├── LICENSE
├── pyproject.toml
├── src/
│   └── nodemedic/
│       ├── __init__.py
│       ├── cli.py
│       ├── parser.py
│       ├── models.py
│       ├── diagnostics.py
│       ├── engine.py
│       ├── rules/
│       │   ├── __init__.py
│       │   ├── structure.py
│       │   ├── nodes.py
│       │   ├── links.py
│       │   └── subgraphs.py
│       └── reporters/
│           ├── __init__.py
│           ├── terminal.py
│           └── json.py
├── tests/
│   ├── fixtures/
│   ├── test_parser.py
│   ├── test_structure.py
│   ├── test_nodes.py
│   ├── test_links.py
│   ├── test_subgraphs.py
│   ├── test_engine.py
│   └── test_reports.py
└── docs/
    ├── architecture.md
    └── diagnostics.md
```

The exact module boundaries may be adjusted during implementation, but parsing, validation, and reporting must remain separate responsibilities.

---

## 4. Parsing and internal data model

The parser should preserve the original JSON data while exposing normalized structures to the diagnostic engine.

It must not attempt to reproduce the entire ComfyUI frontend schema as a strict validation schema. Workflows can contain fields introduced by different frontend versions and extensions.

### Root workflow

Identify and extract:

- Nodes.
- Links.
- Workflow metadata.
- Subgraph definitions.
- Other structures required to resolve graph relationships.

Unknown fields should be retained or ignored safely rather than causing parsing failures.

### Nodes

A normalized node representation should expose:

- Node ID.
- Node type.
- Input definitions.
- Output definitions.
- Widget values.
- Mode and relevant metadata.
- Original source data or a reliable reference to it.

Node IDs should be normalized consistently for comparison while retaining original values for reporting.

### Links

ComfyUI workflow links use a six-element structure:

```text
[id, origin_id, origin_slot, target_id, target_slot, type]
```

Validate:

- Entry length and field types.
- Unique link IDs.
- Existence of source and destination nodes.
- Slot references when sufficient node information exists.
- Consistency with node input/output link references when those fields are present.

Do not assume all node types have identical connection rules. Dynamic and generic connection types must not be incorrectly classified as invalid.

### Subgraphs

Subgraphs are included in v0.1.

The parser must recognise subgraph definitions and subgraph instance nodes, including the relationship between an instance node's type identifier and its corresponding definition.

Support must include:

- Detection and indexing of subgraph definitions.
- Resolution of instance references.
- Missing-definition detection.
- Recursive traversal of nested subgraphs.
- Validation of internal nodes and links.
- Protection against recursive reference loops.
- Context-aware diagnostics identifying the relevant subgraph.

A malformed subgraph must not crash analysis of the entire workflow.

---

## 5. Diagnostic engine

Diagnostics must be independent of the parser and reporters.

Each diagnostic should contain:

- Stable diagnostic code.
- Severity.
- Short title.
- Human-readable explanation.
- File path.
- JSON path where possible.
- Relevant node or link identifier where applicable.
- Suggested remediation.
- Optional structured details.

### Severity levels

| Severity | Meaning |
|---|---|
| Error | A detectable structural problem or invalid reference |
| Warning | A suspicious or incomplete condition that may affect interpretation |
| Info | Useful information that is not necessarily a problem |

### Initial diagnostic catalogue

These are proposed NodeMedic identifiers, not official ComfyUI error codes.

| Code | Description | Severity |
|---|---|---|
| NM101 | Missing or invalid workflow node collection or node entry | Error |
| NM103 | Invalid node slot metadata or output link references | Error |
| NM201 | Duplicate node ID | Error |
| NM202 | Missing or invalid node type | Warning |
| NM203 | Missing or invalid node ID | Error |
| NM301 | Malformed workflow link or invalid link endpoint identifier | Error |
| NM302 | Link references a missing node | Error |
| NM303 | Invalid or out-of-range connection slot | Warning |
| NM304 | Duplicate link ID | Error |
| NM305 | Inconsistent node/link references | Warning |
| NM401 | Missing subgraph definition (root graph) | Error |
| NM402 | Malformed subgraph definition | Error |
| NM403 | Nested subgraph references a missing definition | Error |
| NM404 | Recursive subgraph reference loop | Error |

NM001 (Invalid JSON) and NM501 (Missing or incomplete workflow metadata) from the
original proposal are **not implemented** in v0.1: invalid JSON is reported as an
input error (process exit code 3) rather than a diagnostic, and metadata-completeness
checks are deferred. The implemented catalogue is mirrored in README.md.

Rules should be independently testable and must not rely on console output.

### Validation boundary

Distinguish proven structural defects from conditions NodeMedic cannot determine from a workflow file alone.

For example, a missing model file cannot always be established from workflow JSON alone. A missing custom-node implementation cannot be confirmed without information about the target ComfyUI environment.

Those checks are deferred rather than guessed.

---

## 6. CLI design

Keep the initial interface simple and predictable.

### Check one workflow

```bash
nodemedic check ./workflow.json
```

### JSON output

```bash
nodemedic check ./workflow.json --format json
```

### Scan a directory

```bash
nodemedic scan ./workflows/
```

### Recursive scan

```bash
nodemedic scan ./workflows/ --recursive
```

### Initial options

| Option | Purpose |
|---|---|
| `--format` | `terminal` or `json` |
| `--output` | Write a report to a specified file |
| `--recursive` | Include nested directories during scanning |
| `--severity` | Filter displayed diagnostic severities |
| `--version` | Display installed version |

Directory scanning follows single-file analysis and must not compromise its reliability.

### Exit codes

| Code | Meaning |
|---|---|
| 0 | Analysis completed with no errors; warnings are permitted |
| 1 | Analysis completed and workflow errors were found |
| 2 | Invalid CLI arguments or usage |
| 3 | File access, input reading, JSON parsing, safe-depth, or report writing failure |

Warnings alone do not cause exit code 1. The implementation must document how parse failures are represented in JSON output while retaining the documented process exit code.

---

## 7. Implementation milestones

### Milestone 1 — Project foundation

**Goal:** Establish a working Python package and CLI.

Tasks:

1. Create the package structure.
2. Add `pyproject.toml`.
3. Define package metadata and versioning.
4. Implement CLI argument parsing.
5. Implement file loading and JSON parsing.
6. Define normalized data models.
7. Define the diagnostic data structure.
8. Add unit-test infrastructure.

Acceptance criteria:

- Installs in a clean Python environment.
- `nodemedic --version` works.
- Invalid JSON produces a controlled error.
- File access failures are handled cleanly.
- Source workflow files are never modified.

### Milestone 2 — Workflow structure validation

**Goal:** Validate the basic saved workflow graph.

Tasks:

1. Validate root workflow structure.
2. Extract nodes.
3. Validate node IDs.
4. Detect duplicate node IDs.
5. Extract links.
6. Validate link entry structure.
7. Detect duplicate link IDs.
8. Validate source and destination node references.
9. Validate slot references where possible.
10. Check consistency between node and link references.

Acceptance criteria:

- Valid workflows pass structural validation.
- Each supported structural defect produces the expected diagnostic.
- Invalid references are identified accurately.
- Unknown fields do not cause unnecessary failures.
- Every rule has automated tests.
- Malformed or unhashable node-slot link references (lists, dicts, floats, bools) are handled safely and reported as NM301 instead of crashing.
- The sixth link field (`link_type`) is validated: non-string, non-null values are reported as NM301; null and strings pass.

**Status:** Complete. All acceptance criteria met. Verified: 51/51 unit tests OK, mutation testing all 14 codes CAUGHT-by-expected with no gaps, CLI 36/36 PASS, source immutability confirmed, tested on Python 3.10 and 3.14.

### Milestone 3 — Recursive subgraph validation

**Goal:** Make subgraph-based workflows first-class inputs.

Tasks:

1. Identify subgraph definitions.
2. Identify subgraph instance nodes.
3. Resolve instance identifiers to definitions.
4. Validate missing definitions.
5. Traverse nested subgraphs recursively.
6. Validate internal nodes and links.
7. Detect invalid nested references.
8. Prevent infinite recursion.
9. Preserve subgraph context in diagnostics.
10. Add fixtures for valid and malformed subgraphs.

Acceptance criteria:

- Valid subgraphs are recognised.
- Nested subgraphs are traversed.
- Missing definitions are reported.
- Invalid internal references are reported.
- Recursion loops are handled safely.
- A defect in one subgraph does not terminate the entire analysis.

**Status:** Complete. All acceptance criteria met. Verified: 59/59 unit tests OK (51 M2 + 8 M3 subgraph tests), subgraph fixtures added under tests/fixtures/ and all four consumed by tests, CLI 36/36 PASS, source immutability confirmed. PR #3: https://github.com/BlackKiteLabsHQ/nodemedic/pull/3

### Milestone 4 — Reporting

**Goal:** Produce useful output for humans and automation.

**Status:** Complete. All acceptance criteria met. Verified: 82/82 unit tests OK, CLI 36/36 PASS, source immutability confirmed. Dedicated reporter tests under tests/test_reporters.py cover terminal output, JSON fields/totals, output files, and large reports. JSON report includes schema_version "1.0", analysis_status ("completed"/"failed"), workflow_status ("clean"/"issues_found"/"not_analyzed"), and analysis_error for structured failure reporting with exit code 3 preserved. PR #4 (merged into main): https://github.com/BlackKiteLabsHQ/nodemedic/pull/4

Tasks:

1. Implement terminal reporting.
2. Implement JSON reporting.
3. Include diagnostic codes and severity.
4. Include relevant file and graph context.
5. Include remediation guidance.
6. Implement output-file support.
7. Implement consistent exit-code handling.

Acceptance criteria:

- Terminal reports are readable and actionable.
- JSON output follows the documented versioned schema.
- Reports distinguish analysis failures from workflow findings.
- Input failures produce structured reports when JSON output is selected, while preserving exit code 3.
- Reporter tests cover terminal output, JSON fields/totals, output files, and large reports.
- Output can be consumed by scripts and CI pipelines.

### Milestone 5 — Batch scanning

**Goal:** Analyse collections of workflows.

Tasks:

1. Implement directory scanning.
2. Add optional recursive traversal.
3. Handle unreadable files independently.
4. Aggregate diagnostic totals.
5. Produce consolidated terminal and JSON reports.
6. Ensure one bad workflow does not prevent other files from being analysed.

Acceptance criteria:

- Multiple workflows can be analysed in one command.
- Recursive scanning works when requested.
- Per-file results remain distinguishable.
- Aggregate counts are accurate.

**Status:** Complete. All acceptance criteria met. Verified: 100/100 unit tests OK; CLI scan supports `--format`, `--output`, `--recursive`; per-file fault isolation includes unreadable/unsupported files and analyzer recursion-depth failures; JSON parser nesting failures are converted to controlled input errors; exit codes 0 clean / 1 workflow errors / 3 directory, input, safe-depth, or report-write failures with input failures taking precedence; batch `--output` is protected against aliasing input files (source immutability preserved); warning-only files are classified as clean in aggregate summary; terminal and JSON batch reporters produce consistent output. Tests cover fixture scanning, recursion, output protection, exit-code precedence, warning-only classification, and structured failure reporting.

### Milestone 6 — Release preparation

**Goal:** Prepare a usable first public release.

**Implementation and release-preparation validation (2026-12-20):**

- Windows full suite: 102/102 tests pass on Python 3.10, 3.12, and 3.14.
- Clean wheel build succeeds with the updated setuptools build requirement; clean wheel installs and CLI smoke tests pass on all three Windows Python versions.
- Windows path assertions are platform-neutral; unreadable-file isolation has a deterministic regression test.
- Windows spaced-path validation passed from `D:\Projects\nodemedic test directory`, including editable installation, installed console-script and `python -m nodemedic` invocation, file checks, directory scans, and report paths containing spaces.
- GitHub Actions run [#48](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/50594682760) passed all four Ubuntu/Windows × Python 3.10/3.14 jobs on the M6 implementation commit.
- GitHub Actions run [#49](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/50595930365) passed all four pull-request matrix jobs.
- The CI checkout is pinned to `github.sha` so queued runs test the immutable commit associated with their event.
- The `v0.1.0` tag was retargeted and verified against the final squash merge commit `b1a036d57fe0aa0774f91a8c84a0d442840521f43196c6687efd3c127bca6980`; the GitHub Release was published and independently verified.

Tasks:

1. Add representative workflow fixtures.
2. Add regression tests.
3. Test on Linux and Windows.
4. Verify installation in a clean environment.
5. Finalise README usage instructions.
6. Document supported formats and limitations.
7. Document diagnostic codes.
8. Add architecture documentation.
9. Finalise the licence.
10. Verify that the `v0.1.0` tag points to the final merged release commit and publish the GitHub Release only as an explicitly authorized release action. **Complete:** tag and published release verified on 2026-12-20.

Acceptance criteria:

- Tests pass on supported platforms.
- Installation and CLI instructions are verified.
- The supported input format is clearly documented.
- Known limitations are explicit.
- Release does not require ComfyUI or a GPU.

---

## 8. Post-release milestones (M7-M10)

The detailed scope and acceptance criteria are maintained in [docs/roadmap.md](docs/roadmap.md) and [docs/m10-plan.md](docs/m10-plan.md). Milestones are gated work, not implied permission to publish or release.

- **M7 — Documentation close-out:** complete; documentation-only work and release-state corrections.
- **M8 — Distribution decision and packaging readiness:** complete; GitHub Releases approved as the official distribution channel; PyPI deferred.
- **M9 — Representative workflow validation:** complete; six maintainer-authored synthetic fixtures, with external real-world ComfyUI workflows used only as supplementary evidence. No broad accuracy rate or runtime-compatibility claim is established.
- **M10 — v0.2 corrective, compatibility and offline distribution:** scope approved; implementation in progress on PR #10. Correct accepted v0.1 findings, improve saved ComfyUI UI workflow compatibility, preserve JSON/diagnostic contracts, harden parser/security behavior, and provide standalone Windows/Linux binaries. API prompt JSON analysis is deferred to v0.3.

M10's defining outcomes are more reliable analysis, better saved UI workflow compatibility and practical offline deployment. API prompt JSON analysis, custom-node inventory, model dependency extraction and model path/portability checks are v0.3 candidates, not v0.2 requirements. Do not bundle ComfyUI, models or custom nodes. Preserve the v0.1 JSON report and diagnostic contracts wherever practical. Ordinary analysis remains local, offline and read-only.

Binary distribution requires a documented packaging decision, clean-system validation without Python or runtime downloads, per-component licence/redistribution review, notices, an SBOM, checksums and build provenance. Linux/Windows support must be limited to tested architectures and declared OS baselines. GitHub Releases remain the approved channel; v0.2 publication and asset upload require separate explicit approval.

M10 implementation must follow the approved specification in [docs/m10-plan.md](docs/m10-plan.md), including its work packages, sequencing, security/privacy controls, independent validation and release acceptance criteria. The current implementation and remaining evidence gates are tracked in [PR #10](https://github.com/BlackKiteLabsHQ/nodemedic/pull/10). Do not change the v0.1.0 tag/release, publish packages, merge or upload release assets without separate explicit authorisation.

---

## 9. Testing strategy

Use synthetic fixtures and, only after M9 governance is approved, sanitised real-world saved workflow examples. Synthetic fixtures remain the primary deterministic basis for rule-level tests; real-world corpus tests supplement them and must not silently redefine expected behavior.

Required test categories:

- Valid minimal workflow.
- Invalid JSON.
- Missing root structures.
- Empty workflow.
- Duplicate node IDs.
- Malformed links.
- Missing source and destination nodes.
- Invalid slot references.
- Duplicate link IDs.
- Inconsistent link references.
- Valid subgraph.
- Missing subgraph definition.
- Nested subgraphs.
- Invalid nested references.
- Recursive subgraph loops.
- Unknown fields.
- Large workflow files.
- Multiple workflow files.
- Unreadable files.
- Terminal and JSON output.
- Regression cases for every new or changed diagnostic.
- Cross-platform behavior on the supported Python/OS matrix.
- Representative performance cases when parser, traversal or reporting behavior changes.

For any M9 corpus fixture, retain a manifest entry recording source/provenance, redistribution permission or licence, original format/version where known, sanitisation status, expected-result review and associated regression test. Inspect for personal paths, usernames, tokens, private URLs, credentials and proprietary content before admission. Do not commit a fixture whose provenance, rights or sanitisation cannot be established.

Tests must verify diagnostic code, severity and relevant context, not merely that an error was detected. For externally consumed JSON reports, test schema version, required fields, failure representation and compatibility. Record false positives, false negatives and indeterminate corpus outcomes with rationale; do not overstate what static analysis proves.

---

## 10. Deferred features

These features must not delay v0.1.

| Feature | Target |
|---|---|
| API prompt JSON analysis | v0.3 deferred backlog; not part of v0.2 |
| Custom-node inventory | v0.3 deferred backlog |
| Model dependency extraction | v0.3 deferred backlog |
| Model path and portability checks | v0.3 deferred backlog |
| HTML reports | Later release |
| Installed ComfyUI environment comparison | v0.3 deferred backlog |
| CI integration examples | Later release |
| Workflow compatibility profiles | Later release |

Future custom-node and model checks must use reliable metadata or explicit environment information. NodeMedic must never execute arbitrary custom-node code to discover installed functionality.

---

## 11. Definition of done for v0.1

All implementation, validation and release-publication criteria below are complete for v0.1.0.

- [x] Installs as a Python package.
- [x] Accepts saved ComfyUI UI workflow JSON.
- [x] Clearly rejects unsupported input formats.
- [x] Validates workflow structure.
- [x] Validates nodes and links.
- [x] Resolves and recursively validates subgraphs.
- [x] Reports stable diagnostic codes.
- [x] Supports terminal and JSON reports.
- [x] Supports single-file and directory analysis.
- [x] Returns predictable exit codes.
- [x] Runs without ComfyUI, GPU, or network access.
- [x] Never modifies workflow files.
- [x] Tests pass on Linux and Windows.
- [x] Documentation accurately describes capabilities and limitations.

---

## 12. Implementation order and gate

Implementation order:

1. Project foundation and parser.
2. Data models and diagnostics.
3. Basic workflow structure validation.
4. Node and link validation.
5. Subgraph resolution and recursive validation.
6. Terminal and JSON reporting.
7. Batch scanning.
8. Cross-platform testing.
9. Documentation and release.

M1-M6 implementation, validation, PR #6 merge, v0.1.0 tag verification and GitHub Release publication are complete. M7, M8 and M9 are complete under their recorded scope. M10 is the approved v0.2 corrective, compatibility and offline-distribution milestone; implementation is active on PR #10 and remains subject to independent review and owner-acceptance gates. See [docs/roadmap.md](docs/roadmap.md) and [docs/m10-plan.md](docs/m10-plan.md).

**Scope protection:** Keep v0.1 focused on static analysis of saved UI workflow JSON. Do not introduce runtime execution, automatic repairs, API prompt support, or environment discovery into the first release.

---

## 13. Post-release engineering governance

The following controls apply to M7-M10 and subsequent work. The detailed milestone-specific requirements are maintained in [docs/roadmap.md](docs/roadmap.md).

- **Version and compatibility policy:** document supported Python versions, operating systems, workflow-format assumptions, diagnostic-code stability, JSON report schema compatibility and deprecation policy. Update the policy when support or externally visible behavior changes.
- **Regression requirements:** every new diagnostic or changed behavior requires focused positive and negative tests. Preserve CLI exit-code and report contracts unless a versioned change is explicitly approved.
- **Security and privacy gate:** new filesystem discovery, environment inventory, network access, remote metadata, telemetry, workflow uploads or third-party integrations require documented security/privacy review before implementation.
- **Data-source quality:** external/local metadata sources require documented provenance, licensing constraints, freshness/update cadence, offline/cache behavior and explicit unknown/stale-data handling.
- **Confidence semantics:** distinguish workflow references detected, identifiers inferred, local presence explicitly verified and compatibility verified. A name or metadata match alone is not proof of availability or compatibility.
- **Performance controls:** evaluate parsing, traversal and reporting changes against representative large workflows; record baseline and observed file size, graph size, elapsed time and memory where measurable.
- **Release/change history:** record user-visible behavior changes, compatibility changes, known limitations and release-specific verification.
- **Artifact integrity:** for each release candidate, record source commit, build toolchain, artifact names and hashes, validation results and intended publication destination. Publish only the exact validated artifacts after explicit approval.
- **Scope and evidence discipline:** milestone acceptance does not approve later work. Separate verified behavior from assumptions, inferred metadata and untested claims; checks not run must be recorded as not run, not passed.

Global non-negotiables remain local-first, offline and read-only by default; no workflow execution or custom-node code execution; no automatic node installation, model download or workflow repair; no telemetry or remote workflow upload without separate review and approval.
