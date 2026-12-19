# NodeMedic

A local-first, read-only diagnostic tool for saved ComfyUI UI workflow JSON files.

> **Project status:** M1-M3 complete; M4 reporting corrections in progress; M5-M6 pending.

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

API prompt JSON is a different format and is not supported.

## Requirements

- Python 3.10 or newer (verified on 3.10 and 3.14).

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
```

Reports are written to a separate file. NodeMedic refuses an output path that resolves to the input workflow, including symlink aliases and existing hard links. In JSON mode, input/read/parse failures are emitted as structured JSON reports and still return exit code 3.

You can also run it without installing the console command:

```bash
python -m nodemedic check ./workflow.json
```

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Analysis completed without errors (warnings are allowed) |
| 1 | Analysis completed and workflow errors were found |
| 2 | CLI usage error |
| 3 | Input or report file I/O / JSON parsing error (JSON mode emits a structured analysis-failure report when possible) |

## JSON report contract

JSON reports use schema version 1.0. The top-level fields are schema_version, analysis_status, workflow_status, analysis_error, diagnostics, and summary. analysis_status is completed or failed; workflow_status is clean, issues_found, or not_analyzed. Warning-only findings are still reported as issues_found, but they do not change the process exit code from 0. Input failures populate analysis_error with type, message, and file, leave diagnostics empty, and preserve process exit code 3. Workflow findings are reported separately and retain exit codes 0 (no errors) or 1 (one or more errors).

## Development

Run the test suite with the standard library:

```bash
python -m unittest discover -s tests -v
```

## Limitations

Static analysis cannot guarantee runtime execution. Dynamic node behavior, custom-node availability, model assets, and environment-specific compatibility are not checked. Slot bounds are only checked when the saved workflow contains the corresponding node slot metadata. Unknown fields are tolerated.

## Diagnostic codes

| Code | Meaning |
|---|---|
| NM101 | Invalid graph node collection or node entry |
| NM103 | Invalid node slot metadata or output link references |
| NM201 | Duplicate node ID across the workflow and subgraphs |
| NM202 | Missing or invalid node type |
| NM203 | Missing or invalid node ID |
| NM301 | Malformed link, invalid link endpoint identifier, or malformed node-slot link reference | Error |
| NM302 | Link references a missing node |
| NM303 | Invalid or out-of-range connection slot |
| NM304 | Duplicate link ID across the workflow and subgraphs |
| NM305 | Node input/output link references disagree with graph links |
| NM401 | Root graph references a missing subgraph definition |
| NM402 | Malformed subgraph definition |
| NM403 | Nested subgraph references a missing definition |
| NM404 | Recursive subgraph reference |

NM001 (Invalid JSON) and NM501 (Missing or incomplete workflow metadata) are not
implemented in v0.1; invalid JSON is reported as an input error (exit code 3).

See PLAN.md for the approved technical design and remaining milestones.

## License

MIT. See LICENSE.
