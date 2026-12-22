# M10 — v0.2 Corrective, Compatibility and Offline Distribution Plan

**Milestone:** M10 — v0.2 planning and implementation specification  
**Status:** Implementation in progress; acceptance is not yet achieved. See [docs/m10-acceptance-audit.md](m10-acceptance-audit.md) for the 2026-12-22 evidence-based gate assessment. 
**Branch:** feature/m10-v0.2-planning  
**Baseline:** M9 complete; PR #9 squash merge d240541e9078591d53fa9cf6a087ba3e75c1b7080f0ed78d28f59261e9832615  
**Target:** Deliver a corrective v0.2 release with stronger ComfyUI workflow-format compatibility and practical standalone offline distribution for Windows and Linux.

## 1. Approved product direction

v0.2 is a **corrective, ComfyUI compatibility and offline distribution release**. It is not primarily a workflow portability, dependency-management or installed-environment management product.

The three defining outcomes are:

1. **More reliable:** correct accepted findings from v0.1 and prevent regressions.
2. **More compatible:** support the relevant evolution and variations of ComfyUI saved UI workflows, and support API prompt JSON if technical investigation proves it can be handled reliably.
3. **Easier to deploy offline:** provide standalone Windows and Linux binaries that include the Python runtime and the minimum required NodeMedic runtime dependencies, so a user does not need to install Python or download dependencies to run the supported analysis path.

The product remains a local-first, offline-first, read-only static analyzer. A successful static analysis is not a guarantee of runtime execution.

## 2. Scope and non-goals

### In scope

- Audit and correct accepted v0.1 findings.
- Improve parsing and analysis compatibility for ComfyUI saved UI workflow JSON variants and schema evolution.
- Investigate and, only if reliable, implement ComfyUI API prompt JSON support.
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
- API prompt JSON is a separate representation. First document its actual shape and differences. Support is conditional on a distinct, explicit parser/format boundary, reliable semantics, fixtures and acceptance tests. If it cannot be implemented reliably within v0.2, document the limitation and defer it rather than shipping partial or misleading support.
- Detect and report the input format explicitly where possible. Do not claim that a format is supported merely because JSON parsing succeeds.

### 3.2 Local inventory and privacy

Any installed-environment or filesystem inventory is opt-in and separate from ordinary static workflow analysis.

- The user must explicitly select the directories to inspect.
- No default scan of home directories, whole disks, ComfyUI installations or arbitrary paths.
- No hidden background discovery, telemetry, network lookup or upload.
- No custom-node imports or execution.
- Report only what can be verified from the selected local evidence. A folder/name match is not proof of runtime compatibility.
- Document symlink handling, path boundaries, permission errors, excluded paths, output redaction and data retention.
- If inventory is not required to meet the three defining v0.2 outcomes, defer it.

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
- Determine the build/packaging technology through a documented comparison and a small proof of concept. Do not assume a tool is suitable before validating startup, filesystem access, resource lookup, antivirus behavior, clean-machine execution and artifact size.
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
| M10-C | P1 / conditional | API prompt JSON | Feasibility decision first; support only if reliable and testable |
| M10-D | P0 | Standalone Windows/Linux binaries | Clean-system offline execution without installed Python or runtime downloads |
| M10-E | P0 | JSON report and diagnostic stability | v0.1 consumer contract retained or any approved change documented and tested |
| M10-F | P0 | Security, privacy, offline and parser resilience | Bounded resource use, safe parsing, explicit inventory consent, no hidden network behavior |
| M10-G | P1 | Independent validation and real-world corpus | Independent human review and representative, permission-cleared workflow evidence |
| M10-H | P1 | CI, performance and release readiness | Reproducible build/test pipeline, performance evidence and complete release materials |

### M10-A — Corrective audit

- Review v0.1 issues, PR discussions, accepted audit findings, known limitations, test gaps and user-reported defects.
- Reproduce each finding against the v0.1 baseline before changing behavior.
- Create a traceability table: finding, evidence, severity, reproduction, proposed correction, regression test, status.
- Fix accepted defects; do not expand scope to unrelated refactoring.
- Every deferred item needs an owner-facing rationale and must be visible in release notes or known limitations where relevant.

### M10-B — ComfyUI UI workflow compatibility

- Inspect existing parser/analyzer architecture and map assumptions to actual saved UI workflow structures.
- Identify schema variations using versioned, permission-cleared examples and synthetic fixtures.
- Preserve unknown fields and tolerate optional fields.
- Handle absent, null, malformed and type-variant fields without crashes or misleading success.
- Define format detection and explicit unsupported/ambiguous outcomes.
- Test node collections, links, slot metadata, widget values, groups, subgraphs, nested subgraphs, frontend-added metadata and serialization differences.
- Add regression tests for each supported variation and each accepted bug correction.
- Document supported evidence and limitations; do not claim universal ComfyUI-version compatibility.

### M10-C — API prompt JSON feasibility and conditional support

- Research the API prompt representation from authoritative ComfyUI behavior/source and permission-cleared examples.
- Compare it with saved UI workflow JSON: node mapping, inputs, class_type, links, output nodes, metadata absence and semantic differences.
- Decide whether the current analyzer's rules are meaningful for API prompts or require a separate validation model.
- Write a short design/feasibility record before implementation.
- If supported, expose an explicit format selection or unambiguous safe detection; never route API data through UI parsing merely because both are JSON.
- Keep format-specific rules distinct and report the detected format.
- Add valid, invalid, edge-case and cross-format negative fixtures.
- If semantics are insufficient or schedule/risk is disproportionate, defer API support and document why.

### M10-D — Standalone binaries

- Compare at least two viable packaging approaches or provide a justified reason why only one is viable.
- Prototype on Windows and Linux before committing to a packaging architecture.
- Define supported CPU architectures and OS baselines.
- Bundle only Python and minimum NodeMedic runtime requirements.
- Verify no network access or dependency installation is needed at runtime.
- Test command-line arguments, exit codes, stdout/stderr, Unicode paths, spaces, relative/absolute paths, read-only source handling, report output, permissions and large files.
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

- Establish input byte-size, JSON nesting, node-count, link-count, subgraph-depth and execution-time/resource limits based on measured representative data.
- Ensure malformed or adversarial inputs fail safely with controlled errors, not unhandled exceptions, hangs or unbounded memory use.
- Test deeply nested JSON, huge arrays, duplicate identifiers, recursive subgraphs, pathological references and truncated files.
- Prevent path traversal and unsafe symlink behavior in any optional inventory or file-output path.
- Keep inventory explicitly opt-in and constrained to user-selected directories.
- Verify normal operation with network disabled; use tests or system-level monitoring to demonstrate no outbound calls.
- Do not execute workflow content, custom-node code or embedded commands.
- Avoid logging secrets, full sensitive paths or unnecessary workflow contents.

### M10-G — Independent validation and real-world evidence

- Retain the six M9 synthetic fixtures and expected-result baselines.
- Add real-world UI and (if supported) API workflow examples only where source, permission/licence and sanitisation are documented.
- Include varied ComfyUI versions, graph sizes, subgraphs and uncommon but valid structures.
- Record source/version/provenance, redistribution permission, sanitisation, expected-result reviewer and regression linkage.
- Obtain an independent human reviewer who did not author the relevant parser/rules or expected results.
- Track reviewer disagreements and disposition them explicitly.
- Separate three claims: format/parser compatibility, static structural-analysis correctness, and actual runtime compatibility. Static validation cannot establish the third.
- Do not publish accuracy percentages unless the sample, labels, review method and denominator justify them.

### M10-H — CI, performance and release readiness

- Add CI for supported source/test matrix and platform binary builds.
- Test the packaging workflow on the M10 branch and ensure push/PR triggers cover the intended branch strategy.
- Validate artifact contents, licences, SBOM, hashes and clean-machine execution.
- Define performance targets using representative small, median and large workflows; record file size, node/link counts, elapsed time and memory.
- Run documentation, link, example and release-instruction checks.
- Prepare release notes, known limitations, support matrix and rollback/recovery instructions.
- GitHub Releases remain the approved distribution channel. Do not publish or attach release assets without separate explicit owner approval.

## 5. Implementation sequence and dependency gates

1. **A — Evidence baseline:** inventory accepted v0.1 findings and establish reproducible baseline tests. No broad refactor.
2. **B — Format research:** document UI schema variants and API prompt differences. Decide API feasibility before building support.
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
2. Supported saved UI workflow structures pass the expanded regression corpus.
3. API prompt JSON is either supported with its own reliable parser/validation contract and tests, or explicitly deferred with a documented feasibility decision.
4. Existing JSON report consumers remain compatible, or any approved change includes migration documentation and compatibility tests.
5. Existing diagnostic codes retain their meanings; new/changed codes are documented and tested.
6. Windows and Linux binaries run on clean supported systems without installed Python or development tooling.
7. Runtime operation and normal analysis require no internet access or dependency download.
8. No ComfyUI, models or custom nodes are bundled.
9. Every bundled component has a documented licence/redistribution review; notices and SBOM are included.
10. Checksums, source commit, build toolchain and build provenance are recorded.
11. Parser/resource limits and adversarial-input tests pass.
12. Optional local inventory is opt-in, explicitly directory-scoped and documented; if not essential, it remains deferred.
13. Independent human validation findings are dispositioned; accuracy claims match the evidence.
14. Performance results are recorded against representative workflows.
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
- `docs/m10-validation-report.md` — corpus provenance, independent reviewer, disagreements and evidence limits.
- Update README, PLAN, diagnostics, architecture and release documentation only when behavior/policy is verified.

Do not create empty records as a substitute for completed work. Mark research, tests and reviews as pending until evidence exists.

## 8. Guardrails for implementation agents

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
