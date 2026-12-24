# M10 — v0.2 Corrective, Compatibility and Offline Distribution Plan

**Milestone:** M10 — v0.2 planning and implementation specification
**Status as of 2026-12-24:** Implementation, expanded standalone CLI contract tests and exact-head push/PR CI are substantially complete. M10 acceptance remains blocked by M10-A final owner disposition, M10-G independent human review, and M10-J explicit owner acceptance. See [docs/m10-acceptance-audit.md](m10-acceptance-audit.md) for the current gate assessment.
**Branch:** feature/m10-v0.2-planning
**Baseline:** M9 complete; PR #9 squash merge d240541e9078591d53fa9cf6a087ba3e75c1b7080f0ed78d28f59261e9832615
**Target:** Deliver a corrective v0.2 release with stronger ComfyUI workflow-format compatibility and practical standalone offline distribution for Windows and Linux.

## 1. Approved product direction

v0.2 is a **corrective, ComfyUI compatibility and offline distribution release**. It is not primarily a workflow portability, dependency-management or installed-environment management product.

The three defining outcomes are:

1. **More reliable:** correct accepted findings from v0.1 and prevent regressions.
2. **More compatible:** support the relevant evolution and variations of ComfyUI saved UI workflows, and retain safe API-prompt format detection and controlled rejection; API prompt analysis is deferred to the v0.3 backlog and is not a v0.2 deliverable.
3. **Easier to deploy offline:** provide standalone Windows and Linux binaries that include the Python runtime and the minimum required NodeMedic runtime dependencies, so a user does not need to install Python or download dependencies to run the supported analysis path.

The product remains a local-first, offline-first, read-only static analyzer. A successful static analysis is not a guarantee of runtime execution.

## 2. Scope and non-goals

### In scope

- Audit and correct accepted v0.1 findings.
- Improve parsing and analysis compatibility for ComfyUI saved UI workflow JSON variants and schema evolution.
- Preserve safe API-prompt format detection and controlled rejection; API prompt analysis is deferred to the v0.3 backlog and is not a v0.2 deliverable.
- Preserve the existing JSON report contract throughout v0.2 wherever practical.
- Keep diagnostic identifiers and meanings stable; add new diagnostics only with tests and documentation.
- Produce standalone Windows and Linux binaries with a practical offline installation/use experience.
- Validate binaries on clean systems without a preinstalled Python runtime and without runtime dependency downloads.
- Strengthen parser resilience, resource limits, security/privacy, regression coverage and documentation.
- Add independent human validation and representative real-world workflow evidence before making stronger accuracy claims.

### Explicit non-goals for v0.2

- Bundling ComfyUI itself.
- Bundling models, checkpoints, custom nodes, Python packages belonging to ComfyUI, or other user environments.
- Installing, updating, importing or executing custom nodes.
- Executing workflows or validating dynamic runtime behavior.
- Downloading models, nodes, plugins or metadata.
- Automatic workflow repair or modification.
- Telemetry, hosted analysis, workflow uploads or mandatory network access.
- External metadata services or remote compatibility databases.
- Broad workflow portability management, dependency installation/management or environment remediation.
- Unrestricted filesystem discovery.
- macOS binaries unless separately justified and explicitly approved.
- PyPI publication or changing the approved GitHub-only distribution route.

## 3. Product and operating policies

### 3.1 Input-format policy

- Saved ComfyUI UI workflow JSON is the primary supported format.
- Investigate format variations across ComfyUI versions, including optional/unknown fields, node/widget metadata, links, subgraphs, groups, frontend serialization changes and malformed or partially populated structures.
- Unknown fields should remain tolerated unless a specific field is required for safe interpretation.
- Do not silently reinterpret an unknown or ambiguous structure as valid.
- API prompt JSON is a separate representation. The M10-C feasibility decision is complete: API prompt analysis is deferred to the v0.3 backlog. Keep heuristic classification and controlled rejection only; do not build an API parser, validation engine or API-specific diagnostics in v0.2.
- Detect and report the input format explicitly where possible. Do not claim that a format is supported merely because JSON parsing succeeds.

### 3.2 Local inventory and privacy

Installed-environment and filesystem inventory are excluded from v0.2. No inventory command, background discovery, home-directory scan, ComfyUI installation scan, or arbitrary-path discovery is to be implemented in this milestone. Any future inventory capability belongs in the v0.3 backlog and would require explicit user-selected directories, privacy boundaries, symlink/path handling and separate approval.

### 3.3 Offline-first policy

- Normal analysis must work with networking disabled.
- The binary must not download runtime dependencies on first run or during analysis.
- No mandatory remote metadata, update check, telemetry or activation call.
- External metadata and online enrichment are deferred.
- Any optional future network capability requires separate approval, explicit opt-in and a security/privacy review.

### 3.4 JSON report and diagnostic compatibility

- Preserve the v0.1 JSON report contract throughout v0.2 wherever practical.
- Keep existing field names, types, meanings, status semantics and exit-code behavior stable.
- Treat diagnostic codes as stable public identifiers. Do not repurpose an existing code for a different condition.
- Prefer additive, optional fields and new diagnostic codes over breaking changes.
- If a schema change is necessary, document the reason, migration path and compatibility impact before implementation.
- Keep schema versioning explicit. Do not increment the schema version for harmless internal changes; define the rule for changes that alter consumer-visible semantics.
- Add golden JSON tests and compatibility tests that compare v0.2 output against v0.1 contract expectations.
- Although pre-1.0 semantic versioning permits breaking changes, NodeMedic adopts a stricter project policy for v0.2: avoid incidental breaking changes and require an explicit owner-approved rationale for any unavoidable break.

### 3.5 Distribution and licensing policy

The v0.2 deliverables include standalone binaries for Windows and Linux. The binaries are for NodeMedic only.

- Bundle the Python runtime and the minimum runtime dependencies needed by NodeMedic.
- Do not bundle ComfyUI, models, custom nodes or unrelated third-party software.
- Users should not need Python, pip, an internet connection or a package download to run the binary on a supported clean system.
- Use the documented PyInstaller/Nuitka/zipapp comparison in [docs/m10-binary-distribution.md](m10-binary-distribution.md); PyInstaller is selected for the standard-library-only CLI, with its one-file extraction and licensing constraints documented and reviewed.
- Build separately for each supported OS/architecture. State architecture and minimum OS requirements precisely.
- Linux binary compatibility must be tested against a declared baseline distribution/runtime ABI; do not claim universal Linux compatibility.
- Windows binaries must be tested on a clean supported Windows environment without Python installed.
- Provide checksums, build provenance, version/build identity, installation/use instructions, troubleshooting and a third-party notices/licence bundle.
- Generate and review an SBOM for each binary build.
- Review all bundled runtime components for redistribution rights, licence obligations, notices, source-offer requirements, attribution and any copyleft implications. NodeMedic's MIT licence does not grant redistribution rights to bundled third-party components.
- Keep source distribution available through the approved GitHub repository/release route. No PyPI publication is in scope.

## 4. Work packages and priority

| ID | Priority | Work package | Required outcome |
|---|---|---|---|
| M10-A | P0 | v0.1 findings and corrective audit | Every accepted finding is fixed, tested, or explicitly deferred with rationale |
| M10-B | P0 | ComfyUI UI workflow compatibility | Documented format contract and expanded regression coverage for supported UI workflow variations |
| M10-C | P1 / conditional | API prompt JSON | Complete — analysis deferred to v0.3; retain heuristic detection and controlled rejection only |
| M10-D | P0 | Standalone Windows/Linux binaries | Clean-system offline execution without installed Python or runtime downloads |
| M10-E | P0 | JSON report and diagnostic stability | v0.1 consumer contract retained or any approved change documented and tested |
| M10-F | P0 | Security, privacy, offline and parser resilience | Bounded resource use, safe parsing, filesystem/output-path safety, no hidden network behavior |
| M10-G | P1 | Independent validation and real-world corpus | Independent human review and representative, permission-cleared workflow evidence |
| M10-H | P1 | CI, performance and release readiness | Reproducible build/test pipeline, performance evidence and complete release materials |
| M10-I | P1 | Release hardening and documentation | Release checklist, support matrix, known limitations, release notes, rollback/recovery and exact verification records |
| M10-J | P1 | Owner review and acceptance | Complete evidence report, independent review disposition and explicit owner approval before merge/release |

### M10-A — Corrective audit

- Review v0.1 issues, PR discussions, accepted audit findings, known limitations, test gaps and user-reported defects.
- Reproduce each finding against the v0.1 baseline before changing behavior.
- Create a traceability table: finding, evidence, severity, reproduction, proposed correction, regression test, status.
- Fix accepted defects; do not expand scope to unrelated refactoring.
- Every deferred item needs an owner-facing rationale and must be visible in release notes or known limitations where relevant.

### M10-B — ComfyUI UI workflow compatibility

- Inspect existing parser/analyzer architecture and map assumptions to actual saved UI workflow structures.
- Use maintainer-authored synthetic fixtures as the deterministic regression and acceptance corpus. Supplementary real-world workflow checks may be performed locally and read-only where source handling is authorised; do not add third-party workflow files, model assets or their identifying details to the repository, fixtures, documentation examples, packages or releases.
- Preserve unknown fields and tolerate optional fields.
- Handle absent, null, malformed and type-variant fields without crashes or misleading success.
- Define format detection and explicit unsupported/ambiguous outcomes.
- Test node collections, links, slot metadata, widget values, groups, subgraphs, nested subgraphs, frontend-added metadata and serialization differences.
- Add regression tests for each supported variation and each accepted bug correction.
- Document supported evidence and limitations; do not claim universal ComfyUI-version compatibility.

### M10-C — API prompt JSON feasibility decision (complete; deferred)

- The feasibility review is complete and recorded in [docs/m10-api-json-feasibility.md](m10-api-json-feasibility.md).
- API prompt JSON remains unsupported in v0.2. The parser may classify credible API-shaped input as `api_prompt` and must reject it safely with the existing controlled input error (exit code 3).
- Do not add an API parser, API validation engine, API-specific diagnostics or API support fixtures as part of M10.
- Any future API analysis proposal belongs in the v0.3 backlog and requires a separate scope and acceptance decision.

### M10-D — Standalone binaries

- Packaging approach comparison and selection are documented in [docs/m10-binary-distribution.md](m10-binary-distribution.md). The Windows/Linux CI workflow is the proof of concept; acceptance depends on both target jobs passing on the exact PR head.
- Define supported CPU architectures and OS baselines.
- Bundle only Python and minimum NodeMedic runtime requirements.
- Verify no network access or dependency installation is needed at runtime.
- Run `scripts/smoke_standalone.py` against each built binary to exercise help/version output, restricted child PATH, check/scan commands, Unicode/spaced absolute and relative paths, JSON report output, input/output alias rejection, read-only input, exit codes 1/3 and a large input. Retain the separate network-disabled Linux container smoke test.
- Test clean machines/VMs with no Python, pip, NodeMedic package or development tools installed.
- Record startup time, artifact size and memory use.
- Produce per-platform hashes, SBOM, notices, licence texts, build provenance and reproducible build instructions.
- Review antivirus/endpoint protection false positives and signing requirements; document any signing decision rather than assuming signing is available.

### M10-E — JSON and diagnostic compatibility

- Capture representative v0.1 terminal and JSON outputs as golden contract fixtures.
- Enumerate required and optional JSON fields, types, nullability, ordering assumptions (if any), status meanings and exit codes.
- Enumerate existing diagnostic identifiers and freeze their meanings.
- Add tests proving old consumers can still read v0.2 reports, including clean, warning, error, malformed-input and analysis-failure cases.
- Prefer additive changes. Any unavoidable break requires a migration note, schema policy update, tests and explicit approval.

### M10-F — Security, privacy, offline and parser resilience

- Enforce 10 MiB input, 128 JSON levels, 100,000 aggregate nodes, 200,000 aggregate links, 10,000 subgraph definitions, 32 nested subgraph levels and a cooperative 15-second analyzer budget. Batch scans are capped at 10,000 JSON files, 10,000 directories, 32 directory levels and 120 seconds total. Limits and residual risks are documented in [docs/m10-security-review.md](m10-security-review.md); benchmark thresholds are maintained separately.
- Ensure malformed or adversarial inputs fail safely with controlled errors, not unhandled exceptions, hangs or unbounded memory use.
- Test oversized input, JSON depth, aggregate node/link/subgraph ceilings, nested subgraph depth, symlinked scans, output symlinks, and controlled analyzer timeouts. Retain existing duplicate-identifier, recursive-subgraph and malformed-input regressions.
- Recursive scans prune symlinked directories and skip symlinked workflow files; explicitly supplied input paths remain caller-selected. Report output rejects symlinks and uses same-directory temporary files plus atomic replacement. See [security review](m10-security-review.md).
- Do not implement local inventory in v0.2. It is deferred to the v0.3 backlog.
- Verify normal operation with network disabled; use tests or system-level monitoring to demonstrate no outbound calls.
- Do not execute workflow content, custom-node code or embedded commands.
- Avoid logging secrets, full sensitive paths or unnecessary workflow contents.

### M10-G — Independent validation and real-world evidence

- Retain the six M9 synthetic fixtures and expected-result baselines, plus the seven M10 maintainer-authored synthetic saved-UI fixtures.
- Do not add third-party saved-workflow files as NodeMedic examples or fixtures. Use the maintainer-authored synthetic corpus for expected-result and regression evidence. External real-world workflow validation is supplementary only, may be performed locally/read-only where handling is authorised, and must not be redistributed or used to claim accuracy without independently established ground truth. API prompt examples and analysis are deferred to v0.3.
- Cover varied serialization structures, graph sizes, subgraphs and uncommon but valid structures in the synthetic corpus. Record actual ComfyUI version information for supplementary external observations only when known and authorised.
- Keep source/version/provenance, handling permission and sanitisation records for supplementary external inputs outside the public repository. For any material proposed for redistribution, require explicit permission covering every included component. Record independent expected-result review and regression linkage for maintainer-authored synthetic cases.
- Obtain an independent human reviewer who did not author the relevant parser/rules or expected results.
- Track reviewer disagreements and disposition them explicitly.
- Separate three claims: format/parser compatibility, static structural-analysis correctness, and actual runtime compatibility. Static validation cannot establish the third.
- Do not publish accuracy percentages unless the sample, labels, review method and denominator justify them.

### M10-H — CI, performance and release readiness

- Add CI for supported source/test matrix and platform binary builds.
- Test the packaging workflow on the M10 branch and ensure push/PR triggers cover the intended branch strategy.
- Validate artifact contents, licences, SBOM, hashes and clean-machine execution.
- Run `scripts/benchmark_workflows.py` for deterministic 100-, 5,000- and 20,000-node cases. The large case has a 15-second and 128 MiB Python-traced-allocation regression budget; record file size, graph counts, elapsed time and traced peak. Synthetic measurements do not replace real-export benchmarks.
- Run documentation, link, example and release-instruction checks.
- Prepare release notes, known limitations, support matrix and rollback/recovery instructions.
- GitHub Releases remain the approved distribution channel. Do not publish or attach release assets without separate explicit owner approval.

## 5. Implementation sequence and dependency gates

1. **A — Evidence baseline:** inventory accepted v0.1 findings and establish reproducible baseline tests. No broad refactor.
2. **B — Format research:** document saved UI schema variants and keep the synthetic/external workflow sample evidence limitations explicit. API prompt feasibility is already decided and deferred; no API implementation work is in this sequence.
3. **C — Contracts:** freeze report/diagnostic compatibility rules and define input-format boundaries.
4. **D — Parser and analyzer corrections:** implement corrective fixes and UI compatibility in small vertical slices, each with tests.
5. **E — Resilience and security:** add measured limits and adversarial-input tests; keep offline/read-only behavior.
6. **F — Binary proof of concept:** evaluate packaging options early; validate clean OS images before investing in final build automation.
7. **G — Binary production:** implement reproducible per-platform builds, licence/SBOM/provenance pipeline and clean-system tests.
8. **H — Independent validation:** run the expanded corpus and obtain independent human review; correct disagreements and regressions.
9. **I — Release hardening:** full supported matrix, compatibility tests, performance tests, docs, hashes and release checklist.
10. **J — Owner review:** provide a complete evidence report and request separate approval for PR merge/release publication.

Do not postpone binary feasibility until the end. A packaging proof of concept is an early risk-reduction gate, but it must not displace corrective and compatibility work.

## 6. Definition of done and release acceptance

v0.2 is ready for owner review only when all applicable criteria are met:

1. Every accepted v0.1 finding is resolved or explicitly deferred with evidence and rationale.
2. Supported saved UI workflow structures pass the expanded maintainer-authored synthetic regression corpus; supplementary external checks remain local/read-only and do not become repository examples or an accuracy denominator.
3. API prompt JSON remains unsupported in v0.2; the completed feasibility decision and safe-rejection behavior are documented, with analysis deferred to the v0.3 backlog.
4. Existing JSON report consumers remain compatible, or any approved change includes migration documentation and compatibility tests.
5. Existing diagnostic codes retain their meanings; new/changed codes are documented and tested.
6. Windows and Linux binaries run on clean supported systems without installed Python or development tooling.
7. Runtime operation and normal analysis require no internet access or dependency download.
8. No ComfyUI, models or custom nodes are bundled.
9. Every bundled component has a documented licence/redistribution review; notices and SBOM are included.
10. Checksums, source commit, build toolchain and build provenance are recorded.
11. Parser byte, depth, graph-size and subgraph limits plus the cooperative analysis-time budget and associated adversarial-input tests pass.
12. Local installed-environment inventory is excluded from v0.2 and remains in the v0.3 deferred backlog.
13. Independent human validation findings are dispositioned; accuracy claims match the evidence.
14. Synthetic performance benchmark results are recorded. Any real-export timings remain supplementary, are not a substitute for synthetic ground-truth review, and may be retained or published only where handling permissions allow. Independent reviewer disposition remains required.
15. Installation, usage, supported platforms, known limitations and release notes are complete.
16. All required CI jobs pass on the final candidate commit.

A successful M10 implementation does not itself authorise merging, tagging, publishing, uploading release assets or announcing a release. Those actions require separate explicit approval.

## 7. Required implementation records

Maintain these records as work proceeds:

- `docs/m10-findings-traceability.md` — accepted v0.1 findings and disposition.
- `docs/m10-format-compatibility.md` — UI/API format research, supported variants and limitations.
- `docs/m10-json-contract.md` — JSON report and diagnostic compatibility contract.
- `docs/m10-binary-distribution.md` — packaging decision, platform matrix, clean-system results, licences, SBOM and provenance.
- `docs/m10-security-review.md` — parser limits, filesystem boundaries, offline verification and threat review.
- `docs/m10-validation-report.md` — corpus provenance, expected-result evidence, independent reviewer status and limitations.
- `docs/m10-release-checklist.md` — release hardening, artifact verification, rollback and explicit approval gates.
- `docs/m10-support-matrix.md` — candidate Python/OS/binary and ComfyUI format support boundaries.
- `docs/release-notes-v0.2.0-draft.md` — draft release notes, compatibility and known limitations.
- `docs/m10-validation-report.md` — corpus provenance, independent reviewer, disagreements and evidence limits.
- Update README, PLAN, diagnostics, architecture and release documentation only when behavior/policy is verified.

Do not create empty records as a substitute for completed work. Mark research, tests and reviews as pending until evidence exists.

## 8. Explicit v0.3 deferred backlog

The following capabilities are **not v0.2 requirements and must not be pulled into M10 implementation**. They are recorded as candidates for a separately planned v0.3 release; this list is not automatic authorization or a commitment to implement every item.

- API prompt JSON analysis and validation (M10-C feasibility decision complete; current behavior remains detect-and-reject).
- NM501 missing/incomplete workflow metadata diagnostics.
- macOS standalone binaries and macOS platform support.
- Opt-in installed-environment/custom-node inventory over user-selected directories.
- External metadata services, remote compatibility databases and online enrichment.
- Dependency installation, custom-node installation/update, environment remediation and broad workflow portability management.
- Model/checkpoint dependency extraction and model path/portability checks.
- Automatic workflow repair or modification.
- Workflow runtime execution, dynamic validation and custom-node execution/testing.
- Bundling ComfyUI, models, checkpoints, custom nodes or their dependencies.
- Telemetry, hosted analysis, workflow uploads, remote processing or mandatory network services.
- PyPI publication; GitHub Releases remain the approved route unless a later distribution review and explicit approval changes that decision.

Each candidate requires a separate v0.3 design, security/privacy/licensing review where applicable, acceptance criteria, and explicit owner approval before implementation. None is implied by this backlog entry.

## 9. Guardrails for implementation agents

- Work only on the M10 branch unless the owner directs otherwise.
- Start by reading this plan and the current source/tests; do not assume the plan describes current code internals.
- Do not change v0.1.0 tag/release or publish artifacts.
- Do not silently change public report fields, diagnostic meanings, CLI options or exit codes.
- Do not add network calls, telemetry, auto-updates, downloads or arbitrary code execution.
- Do not add broad inventory scanning.
- Do not commit third-party workflows, models, custom nodes, private paths, credentials or unlicensed samples.
- Keep changes small, test each slice, and stop when a prerequisite is unclear rather than inventing behavior.
- Record exact commands, tool versions, test results and any unrun checks.
- If a lower-capability model cannot safely reason about a change, it must stop and provide a concise blocker report rather than guess.
