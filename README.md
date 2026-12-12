# NodeMedic

A local-first, read-only diagnostic tool for saved ComfyUI UI workflow JSON files.

> **Project status:** Initial implementation in progress (Milestone 1).

NodeMedic statically inspects workflow files without launching ComfyUI, loading models, importing custom-node code, or requiring a GPU. It is designed to identify structural problems and produce actionable diagnostics before a workflow is used or shared.

## Current scope

- Read saved ComfyUI **UI workflow JSON** files.
- Validate basic node and link structure.
- Detect duplicate node IDs and link IDs.
- Detect links that reference missing nodes.
- Produce terminal or JSON diagnostics.
- Run locally without network access or third-party runtime dependencies.
- Leave inspected workflow files unchanged.

API prompt JSON is a different format and is not supported by this release.

## Requirements

- Python 3.10 or newer.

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
| 3 | Input or report file I/O / JSON parsing error |

## Development

Run the current test suite with the standard library:

```bash
python -m unittest discover -s tests -v
```

## Limitations

Static analysis cannot guarantee runtime execution. Custom-node behavior, installed node availability, model assets, and environment-specific compatibility are not yet checked. Recursive subgraph validation and directory scanning are planned work.

See [PLAN.md](PLAN.md) for the approved technical design and milestone breakdown.

## License

MIT. See [LICENSE](LICENSE).
