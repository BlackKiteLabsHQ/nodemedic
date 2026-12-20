# NodeMedic Architecture

## Overview

NodeMedic is a static diagnostic tool for saved ComfyUI UI workflow JSON files. It analyses workflow structure without launching ComfyUI, loading models, importing custom-node code, or executing workflows.

The design is layered, local-first, offline, and read-only.

## Layers

1. **CLI** (`src/nodemedic/cli.py`)
   - Argument parsing with argparse.
   - Subcommands: `check` (single file), `scan` (directory).
   - Options: `--format terminal|json`, `--output path`, `--recursive`.
   - Exit codes: 0 clean, 1 workflow errors, 2 CLI usage, 3 input/I/O or parse failure.
   - Read-only guarantee: output path is checked against input path (direct, symlink, hard-link aliasing rejected).

2. **Parser** (`src/nodemedic/parser.py`)
   - Loads and parses saved ComfyUI UI workflow JSON.
   - Acceptance gate: rejects invalid JSON, non-object roots, missing/non-list `nodes`, non-list `links`, and API-prompt-shaped input.
   - Returns a `ParsedWorkflow` with normalized nodes, links, and definitions.

3. **Models** (`src/nodemedic/models.py`)
   - `Diagnostic`: code, severity, title, message, file path, JSON path, node/link id, remediation, details.
   - `WorkflowNode`, `WorkflowLink`: normalized graph elements retaining source context.
   - `ParsedWorkflow`: parser output container.
   - `ScanResult`: per-file result for directory scans (file_path, diagnostics, analysis_error, exit_code).

4. **Diagnostic engine** (`src/nodemedic/engine.py`)
   - Independent validation rules producing `Diagnostic` objects.
   - Subgraph recursion guarded by `definition_stack` / `visited_definitions` to prevent infinite loops.
   - Diagnostic codes NM101–NM404.

5. **Reporters** (`src/nodemedic/reporters/`)
   - `terminal.py`: human-readable rendering, plus `render_batch` for directory scans.
   - `json_report.py`: versioned JSON (`schema_version: "1.0"`), plus `render_batch` for directory scans.
   - Batch output includes per-file results (`files[]`) and aggregate `summary`.

## Data flow

```
workflow.json
    |
    v
Parser (load_workflow)  --->  ParsedWorkflow
    |                              |
    v                              v
WorkflowInputError (exit 3)   Engine (analyze_workflow)
                                              |
                                              v
                                      tuple[Diagnostic]
                                              |
                                              v
                                      Reporter (terminal or JSON)
                                              |
                                              v
                                      printed or written to --output
```

For `scan`, the parser+engine+reporter pipeline runs once per `.json` file. Each file is analysed independently; one failing file does not stop the others. Results are aggregated into a batch report.

## Design principles

- Local-first and offline. No network access in the analysis path.
- Read-only: never modify source workflow files.
- No GPU or running ComfyUI requirement.
- No automatic installation, repair, or model downloads.
- Tolerant of schema evolution and unknown fields.
- Stable, actionable diagnostics.
- Minimal dependencies (Python standard library only).

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Analysis completed with no errors; warnings are permitted |
| 1 | Workflow errors were found |
| 2 | Invalid CLI arguments or usage |
| 3 | File access, input reading, or JSON parsing failure |

For directory scans, exit code 3 takes precedence over exit code 1 if any file has an input error.

## Diagnostic codes

| Code | Meaning |
|------|---------|
| NM101 | Missing or invalid workflow node collection or node entry |
| NM103 | Invalid node slot metadata or output link references |
| NM201 | Duplicate node ID |
| NM202 | Missing or invalid node type |
| NM203 | Missing or invalid node ID |
| NM301 | Malformed workflow link or invalid link endpoint identifier |
| NM302 | Link references a missing node |
| NM303 | Invalid or out-of-range connection slot |
| NM304 | Duplicate link ID |
| NM305 | Inconsistent node/link references |
| NM401 | Missing subgraph definition (root graph) |
| NM402 | Malformed subgraph definition |
| NM403 | Nested subgraph references a missing definition |
| NM404 | Recursive subgraph reference loop |

NM001 (invalid JSON) is reported as an input error (exit 3), not a diagnostic. NM501 (metadata completeness) is deferred.