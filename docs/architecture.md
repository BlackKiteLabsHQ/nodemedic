# NodeMedic Architecture

## Overview

NodeMedic is a static diagnostic tool for saved ComfyUI UI workflow JSON files. It analyses workflow structure without launching ComfyUI, loading models, importing custom-node code, or executing workflows.

The design is layered, local-first, offline, and read-only. It requires Python 3.10+ and has no third-party runtime dependencies.

## Components

1. **CLI** (`src/nodemedic/cli.py`)
   - Parses `check` (single file) and `scan` (directory) commands.
   - Supports terminal and versioned JSON output, optional report files, and recursive directory scanning.
   - Maps outcomes to process exit codes: 0 clean/warnings only, 1 workflow errors, 2 CLI usage, 3 input, safe-depth, directory, or report I/O failure.
   - Rejects report paths that alias an input workflow by direct path, symlink, or existing hard link.

2. **Parser** (`src/nodemedic/parser.py`)
   - Reads UTF-8 JSON and validates the supported saved UI workflow shape.
   - Rejects invalid JSON, non-object roots, missing/non-list `nodes`, non-list `links`, and API-prompt-shaped input.
   - Converts read, Unicode, parse, and JSON nesting failures into `WorkflowInputError`.
   - Returns a `ParsedWorkflow` containing the source document and normalized graph elements.

3. **Models** (`src/nodemedic/models.py`)
   - `Diagnostic`: code, severity, title, message, file path, JSON path, node/link ID, remediation, and details.
   - `WorkflowNode` and `WorkflowLink`: normalized graph elements retaining source context.
   - `ParsedWorkflow`: parser output.
   - `ScanResult`: per-file scan result, diagnostics, optional analysis error, and per-file exit code.

4. **Diagnostic engine** (`src/nodemedic/engine.py`, `src/nodemedic/diagnostics.py`)
   - Applies independent structural validation rules and emits stable NM-series diagnostics.
   - Validates node and link IDs, endpoints, slots, node/link references, and subgraph definitions.
   - Guards recursive subgraph references and tracks graph-scope IDs.

5. **Directory scanner** (`src/nodemedic/scanner.py`)
   - Discovers `.json` files in a directory, optionally recursively.
   - Isolates each file's input and analysis failures so remaining files are still processed.
   - Sorts results by path and preserves per-file exit status.

6. **Reporters** (`src/nodemedic/reporters/`)
   - `terminal.py`: human-readable single-file and batch output.
   - `json_report.py`: JSON schema version 1.0 and batch output with per-file results and aggregate summary.

## Data flow

```text
workflow.json
    |
    v
CLI check / scan
    |
    v
Parser (load_workflow) ---- input/read/JSON/safe-depth error ---> exit 3
    |
    v
ParsedWorkflow
    |
    v
Diagnostic engine (analyze_workflow)
    |
    v
Diagnostic objects
    |
    v
Terminal or JSON reporter
    |
    v
stdout or separate --output report
```

For `scan`, the parser/engine pipeline runs independently for each discovered JSON file. A failed file is represented in the batch result and does not prevent analysis of other files.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Analysis completed without workflow errors; warnings are permitted. |
| 1 | Analysis completed and one or more workflow errors were found. |
| 2 | Invalid CLI arguments or command usage. |
| 3 | Directory/input/read/parse failure, safe-depth failure, or report-write failure. |

For directory scans, input or safe-depth failures take precedence over workflow errors. A report-write failure also returns 3. Warning-only files do not cause exit code 1.

## Diagnostic catalogue

See [diagnostics.md](diagnostics.md) for the implemented NM101–NM404 reference. Invalid JSON and file-read failures are input errors (exit 3), not diagnostic codes. NM501 metadata completeness checks are deferred.

## Design constraints

- Local-first and offline; no network access in the analysis path.
- Read-only: source workflow files are never modified.
- No GPU, running ComfyUI instance, or model assets required.
- No automatic installation, repair, model downloads, or workflow execution.
- Unknown fields are tolerated to accommodate workflow/schema evolution.
- Only saved ComfyUI UI workflow JSON is supported; API prompt JSON is not.
