# NodeMedic

A local-first diagnostic tool for ComfyUI workflow files.

> **Project status:** Planning — initial implementation has not started.

NodeMedic inspects ComfyUI workflow JSON files without launching ComfyUI, loading models, or requiring a GPU. Its purpose is to identify likely workflow problems and produce clear, actionable diagnostic reports before a workflow is opened or shared.

## Planned features

- **Workflow validation:** Detect malformed JSON, missing fields, invalid node references, and broken or inconsistent links where the workflow format makes this possible.
- **Node availability:** Compare workflow node types with a supplied or locally discovered inventory of available custom nodes.
- **Model dependencies:** Identify referenced checkpoints, LoRAs, VAEs, embeddings, and other assets where those references are represented in the workflow.
- **Portability checks:** Flag machine-specific paths and dependencies that may not exist on another installation.
- **Batch scanning:** Inspect a directory of workflow files in one run.
- **Reports:** Provide readable terminal output and machine-readable JSON, with an HTML report planned.

Example command-line interface (planned):

```bash
nodemedic check ./workflow.json
nodemedic scan ./workflows/ --format html --output ./report.html
```

The command syntax may change during implementation.

## Design principles

- **Read-only:** Never modify workflow files.
- **Local-first:** Workflow contents remain on the user's machine.
- **Offline core:** No hosted service or paid API is required.
- **No telemetry:** No usage tracking or automatic uploads.
- **Minimal dependencies:** Keep installation and maintenance straightforward.
- **Honest diagnostics:** Distinguish confirmed structural errors from warnings and conditions that cannot be verified without a running ComfyUI installation.

A successful static check does not guarantee that a workflow will execute. Runtime compatibility, custom-node behavior, model availability, and environment-specific issues may require validation inside ComfyUI.

## Initial roadmap

1. Implement JSON loading and clear parse errors.
2. Validate basic workflow structure, nodes, and links.
3. Add dependency and custom-node analysis.
4. Add directory scanning and JSON/HTML reporting.
5. Add tests, documentation, packaging, and a first release.

## Acceptance criteria

The initial release should:

- Inspect workflows without starting ComfyUI or using a GPU.
- Report malformed files and identifiable structural problems clearly.
- Use stable diagnostic identifiers suitable for scripts and issue reports.
- Label uncertain findings as warnings rather than confirmed failures.
- Leave all inspected files unchanged.
- Work locally without accounts, telemetry, or paid services.

## Non-goals

NodeMedic is not intended to execute workflows, install or repair custom nodes, download models, guarantee compatibility, or upload workflows to a remote analysis service.

## Development

The implementation language and packaging approach will be selected during the initial development phase. Contributions and bug reports will be considered, but this project does not promise personal support or response times.

## License

A license will be selected before the first public release.
