# NodeMedic

A local-first, read-only diagnostic tool for saved ComfyUI UI workflow JSON files.

> **Project status:** v0.1.0 released. M1-M9 are complete. M8 records the approved GitHub-only distribution decision (PyPI deferred); M9's synthetic regression corpus and supplementary external validation are complete through [PR #9](https://github.com/BlackKiteLabsHQ/nodemedic/pull/9). M10's v0.2 scope is approved and implementation is in progress on `feature/m10-v0.2-planning`; the milestone is not yet accepted or release-ready. Current evidence shows UI-format and JSON-contract implementation, API prompt JSON deferred, bounded parser and incremental scanner hardening, and Windows/Linux binary build pipelines implemented. Historical exact-head push and PR CI passed on `e9922254`, including the extended standalone CLI smoke test. The post-audit hardening changes passed exact-head push and PR test, packaging and standalone CI on a581f699. M10-A owner disposition, M10-G independent human review and M10-J owner acceptance remain open. Independent human review and owner acceptance remain outstanding. See [docs/roadmap.md](docs/roadmap.md), [docs/m10-plan.md](docs/m10-plan.md), and the [M10 acceptance audit](docs/m10-acceptance-audit.md).

NodeMedic statically inspects workflow files without launching ComfyUI, loading models, importing custom-node code, or requiring a GPU. It identifies detectable graph-structure problems and produces actionable diagnostics before a workflow is used or shared.

## Current scope

- Read saved ComfyUI UI workflow JSON files.
- Validate root graph node and link structure.
- Resolve subgraph instances against definitions.subgraphs.
- Recursively validate nested subgraphs and their internal links.
- Recognise subgraph boundary pseudo-nodes (-10 and -20) inside definitions.
- Detect duplicate node/link IDs, missing endpoints and definitions, recursive subgraph references, malformed slot metadata, and inconsistent node/link references.
- Produce terminal or versioned JSON diagnostics, including structured input-failure reports.
- Run locally without network access or third-party runtime dependencies.
- Leave inspected workflow files unchanged; report output paths that alias the input are rejected.

API prompt JSON is a different format and remains unsupported in v0.2. M10-C's completed feasibility decision defers API analysis to the v0.3 backlog because the API representation requires a separate parser and validation contract. The current parser heuristically classifies credible API-prompt-shaped input and rejects it with exit code 3; it does not validate API prompts. See [the M10-C feasibility decision](docs/m10-api-json-feasibility.md) and the [v0.3 deferred backlog](docs/roadmap.md#v03--deferred-feature-backlog-not-yet-approved-for-implementation).

## Requirements

- Python 3.10 or newer. The v0.2 CI matrix targets Python 3.10, 3.12 and 3.14; support claims depend on passing checks for the release candidate.

## Install from a checkout

```bash
python -m venv .venv
# Linux/macOS
. .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1

python -m pip install -e .
```

## Usage

```bash
nodemedic --version
nodemedic check ./workflow.json
nodemedic check ./workflow.json --format json
nodemedic check ./workflow.json --format json --output report.json
nodemedic scan ./workflows/
nodemedic scan ./workflows/ --recursive --format json --output batch-report.json
```

See **Batch scanning** below for directory-scan behavior and batch report details.

Reports are written to a separate file. NodeMedic refuses an output path that resolves to the input workflow, including symlink aliases and existing hard links; report destinations that are symlinks are rejected and output files are atomically replaced. In JSON mode, input/read/parse failures are emitted as structured JSON reports and still return exit code 3.

You can also run it without installing the console command:

```bash
python -m nodemedic check ./workflow.json
```

## Batch scanning

Scan all `.json` workflow files in a directory, or include nested directories with `--recursive`:

```bash
nodemedic scan ./workflows/
nodemedic scan ./workflows/ --recursive
nodemedic scan ./workflows/ --recursive --format json
nodemedic scan ./workflows/ --recursive --format json --output ../workflow-report.json
```

Each file is analysed independently and results are sorted by path. A malformed, unsupported, unreadable, oversized, structurally excessive, or analyzer-time-limited file is recorded as a per-file failure without stopping the remaining scan. Warning-only findings are reported but do not cause exit code 1. If any file has an input or safe-depth failure, the overall scan returns exit code 3; otherwise it returns 1 when one or more workflows contain errors, or 0 when no workflow errors are found. Batch JSON reports contain `batch_status`, per-file results in `files[]`, and aggregate counts in `summary`; each file entry includes its own `exit_code` and either diagnostics or an `analysis_error`. Keep a JSON report output outside the scanned directory so it is not treated as an input on a later scan.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Analysis completed without errors (warnings are allowed) |
| 1 | Analysis completed and workflow errors were found |
| 2 | CLI usage error |
| 3 | Input, parsing, parser/resource/time-limit, or report file I/O failure (JSON mode emits a structured analysis-failure report when possible) |

## JSON report contract

JSON reports use schema version 1.0. The top-level fields are schema_version, format, analysis_status, workflow_status, analysis_error, diagnostics, and summary; format is additive in v0.2. analysis_status is completed or failed; workflow_status is clean, issues_found, or not_analyzed. Warning-only findings are still reported as issues_found, but they do not change the process exit code from 0. Input failures populate analysis_error with type, message, and file, leave diagnostics empty, and preserve process exit code 3. Workflow findings are reported separately and retain exit codes 0 (no errors) or 1 (one or more errors).

## M10 implementation status

The approved M10 scope remains a corrective, ComfyUI compatibility and offline-distribution release. Implementation is underway; acceptance remains gated on exact-head verification and independent review:

- Resolve accepted v0.1 findings with traceable regression tests.
- Improve compatibility with saved ComfyUI UI workflow JSON variations; current M10-B coverage includes seven synthetic fixtures and supplementary external visual-open evidence, not universal version compatibility.
- Retain heuristic API-prompt classification and controlled rejection; API prompt analysis is deferred to v0.3.
- Build standalone Windows x86-64 and Linux x86-64 binaries using the documented PyInstaller selection; the Linux baseline is Ubuntu 22.04 / glibc 2.35.
- Preserve the existing JSON report and diagnostic contracts wherever practical.
- Enforce bounded parser/graph/subgraph limits, a cooperative analysis time budget, symlink-safe scans and atomic report writes.
- Keep analysis local, offline and read-only. Do not bundle ComfyUI, models or custom nodes.

The branch contains binary build workflows and scripts for notices, SBOM, checksums and provenance. These are not release assets. Post-audit code candidate a581f699 passed exact-head push and PR test, packaging and standalone workflows. Both platform bundles from that code candidate were inspected; all manifest-listed hashes matched and both SBOMs validated. The latest documentation-only branch head 1d6bdd also passed full push and PR CI. Independent human review and owner acceptance remain pending. GitHub Releases remain the approved distribution channel; v0.2 publication and asset upload require separate approval. See [the M10 implementation specification](docs/m10-plan.md), [binary distribution decision](docs/m10-binary-distribution.md), [security review](docs/m10-security-review.md), [validation report](docs/m10-validation-report.md), [support matrix](docs/m10-support-matrix.md), [draft release notes](docs/release-notes-v0.2.0-draft.md), [release checklist](docs/m10-release-checklist.md), and [acceptance audit](docs/m10-acceptance-audit.md).

## Deferred to v0.3

The following are not v0.2 features: API prompt analysis, NM501 metadata diagnostics, macOS binaries, installed-environment inventory, external metadata services, dependency/environment management, model/checkpoint dependency extraction and model path/portability checks, automatic workflow repair, runtime execution/custom-node testing, bundling ComfyUI/models/custom nodes, telemetry/hosted analysis/workflow uploads, and PyPI publication. These are candidates for separate v0.3 planning, not commitments to ship. See the [roadmap](docs/roadmap.md#v03--deferred-feature-backlog-not-yet-approved-for-implementation).

## Development

Run the test suite with the standard library:

```bash
python -m unittest discover -s tests -v
```

## Limitations

Static analysis cannot guarantee runtime execution. Dynamic node behavior, custom-node availability, model assets, and environment-specific compatibility are not checked. Slot bounds are only checked when the saved workflow contains the corresponding node slot metadata. Unknown fields are tolerated. The standalone Linux one-file binary extracts its runtime to a temporary directory and cannot run when that location is mounted `noexec`; configure an execution-enabled temporary location (such as `TMPDIR`) or use a separately approved alternative build.

## Diagnostic codes

| Code | Meaning |
|---|---|
| NM101 | Invalid graph node collection or node entry |
| NM103 | Invalid node slot metadata or output link references |
| NM201 | Duplicate node ID across the workflow and subgraphs |
| NM202 | Missing or invalid node type |
| NM203 | Missing or invalid node ID |
| NM301 | Malformed link, invalid link endpoint identifier, or malformed node-slot link reference |
| NM302 | Link references a missing node |
| NM303 | Invalid or out-of-range connection slot |
| NM304 | Duplicate link ID across the workflow and subgraphs |
| NM305 | Node input/output link references disagree with graph links |
| NM401 | Root graph references a missing subgraph definition |
| NM402 | Malformed subgraph definition |
| NM403 | Nested subgraph references a missing definition |
| NM404 | Recursive subgraph reference |

NM001 (Invalid JSON) is not a diagnostic code; invalid JSON is reported as an input error (exit code 3). NM501 (missing or incomplete workflow metadata) remains deferred to v0.3.

See [docs/architecture.md](docs/architecture.md) for the component/data-flow overview, [docs/diagnostics.md](docs/diagnostics.md) for the implemented diagnostic reference, [docs/roadmap.md](docs/roadmap.md) for milestone status, [docs/m10-plan.md](docs/m10-plan.md) for the v0.2 planning proposal, and PLAN.md for the technical design and implementation history.

## License

MIT. See LICENSE.
