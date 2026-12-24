# M10-F — Security, Privacy and Parser Resilience Review

**Review type:** Source-level security and resilience review for v0.2
**Status:** The a581f699 post-audit candidate passed exact-head push and PR tests, packaging and standalone CI. Subsequent parser, scanner and standalone-bundle hardening changes are recorded below and are awaiting exact-head CI. The historical 193-test matrix covered Python 3.10, 3.12 and 3.14 on Ubuntu and Windows. Independent human reviewer confirmation and owner acceptance remain open.
**Scope:** Local file parsing, graph traversal, directory scanning, report output and offline behavior. This is not a penetration test or a formal security certification.

## 1. Threat model and data boundary

NodeMedic accepts a workflow file explicitly supplied to `check`, or JSON files found beneath a directory explicitly supplied to `scan`. Input is treated as untrusted data. The analyzer does not execute workflow nodes, import custom-node modules, load models, run embedded commands, contact ComfyUI, or request external metadata.

Workflow contents and local paths may be sensitive. Reports are written only when the user explicitly supplies `--output`; ordinary output is stdout. No telemetry, upload, remote processing, or background filesystem inventory is implemented.

## 2. Enforced parser and analysis budgets

| Control | Limit | Enforcement point | Failure behavior |
|---|---:|---|---|
| Input file size | 10 MiB | Binary file read is capped at limit + 1 byte; no stat-then-unbounded-read sequence | Controlled input error, exit 3 |
| JSON integer token | 4,300 decimal digits | Explicit parse_int limit, consistent on Python 3.10+ and independent of interpreter defaults | Controlled input error, exit 3 |
| JSON nesting | 128 levels | Iterative post-decode structural walk | Controlled input error, exit 3 |
| Total graph nodes | 100,000 | Count across graph `nodes` arrays during structural walk | Controlled input error, exit 3 |
| Total graph links | 200,000 | Count across graph `links` arrays during structural walk | Controlled input error, exit 3 |
| Subgraph definitions | 10,000 | Count across `subgraphs` arrays | Controlled input error, exit 3 |
| Nested subgraph depth | 32 | Count nested `subgraphs` levels | Controlled input error, exit 3 |
| Analyzer wall-clock budget | 15 seconds per workflow | Deadline checks in graph, node, link, definition and slot traversals | Controlled analysis error, exit 3 |
| Batch JSON files | 10,000 files | Directory scanner before analysis | Controlled scan-limit result, exit 3 |
| Batch directory traversal | 10,000 directories and 32 levels | Recursive scanner prunes symlinked directories and enforces count/depth limits | Controlled scan-limit result, exit 3 |
| Batch total time | 120 seconds | Deadline checked during traversal and between files | Controlled scan-limit result, exit 3 |

The byte cap is enforced on the actual read, so a file that grows after metadata inspection cannot cause an unbounded read. The JSON structural walk is iterative. JSON decoder recursion failures and analyzer recursion failures are converted to controlled errors.

The caps are explicit conservative safety ceilings, not claims that all ComfyUI workflows approach these sizes. The benchmark script establishes a separate 20,000-node regression budget; `tracemalloc` does not measure native allocations or total process RSS.

## 3. Filesystem and report-output controls

- Non-recursive directory scans inspect only immediate JSON files.
- Recursive and non-recursive scans use incremental `os.scandir()` iterators. They do not materialise directory listings; recursive traversal retains one iterator per active directory, prunes symlinked directories and excludes symlinked JSON files.
- Batch scans are capped at 100,000 enumerated entries, 10,000 JSON files, 10,000 directories, 32 directory levels and 120 seconds total. Entry and time checks run as each entry is yielded; the candidate-path buffer is capped at 10,000.
- If enumeration fails or is truncated while an existing report-output path is supplied, the scanner refuses to write to that path because an undiscovered input or hard-link alias cannot be ruled out. Partial scan results remain reportable on stdout; the existing output file is preserved.
- Malformed non-array values stored under a `subgraphs` key are traversed by the generic bounded walker rather than skipped, so they remain subject to JSON-depth and aggregate-entry limits.
- A directly supplied workflow path may be a symlink because the caller explicitly selected that input path; this is not implicit directory discovery.
- A report output path that is a symlink is rejected.
- Report files are written to a temporary file in the destination directory, flushed, then atomically replaced. This avoids following an output symlink and avoids truncating a workflow through a hard-link/path race after the earlier input/output identity check.
- The existing input/output same-file check remains in place for direct paths, symlinks and hard links.
- Report output does not create missing parent directories; write failures return a controlled error.
- Standalone bundle assembly refuses a symlinked `dist` parent. The bundle smoke validator rejects unsafe cross-platform manifest paths, requires the executable and documented notice/SBOM/provenance/performance files, and verifies exact manifest coverage and hashes.

## 4. Offline and read-only properties

The runtime has no declared third-party dependencies (`dependencies = []`) and the application source path contains no network client or update-check feature. The standalone workflow additionally runs the Linux executable inside an Ubuntu 22.04 container with `--network none`, no Python interpreter and read-only mounted input. Windows smoke tests remove Python from PATH before executing the binary. PyInstaller one-file mode extracts its runtime to a temporary directory; Linux `noexec` temporary mounts are incompatible unless an execution-enabled temporary location is configured. Abnormal termination can leave extraction directories behind.

These are source and CI design controls. The recorded Linux network-disabled container smoke test passed on verified head `e9922254`; this is not a packet-capture or host-level outbound-connection audit. The extended CLI contract test and generated standalone README also passed exact-head push and PR CI. No packet-capture or host-level outbound-connection audit is claimed.

## 5. Regression tests added

- Bounded input-size behavior, including exact-limit acceptance and oversized rejection.
- JSON depth ceiling.
- Aggregate node, link and subgraph-definition ceilings.
- Explicit nested-subgraph depth ceiling.
- Symlinked JSON file exclusion.
- Symlinked directory pruning during recursive scans.
- Batch file-count, aggregate-entry, directory-count, traversal-depth and total-time ceilings, including deterministic tests proving enumeration stops at the entry boundary without materialising the rest of a large directory.
- Report output symlink rejection without modifying the target.
- Controlled CLI reporting when the analysis wall-clock budget is exceeded.

## 6. Residual risks and limitations

- Structural caps are checked after JSON decoding. The 10 MiB read ceiling bounds input bytes; the standard-library JSON decoder can still allocate objects before structural counts are evaluated. Decoder recursion errors are handled.
- The 15-second budget is cooperative: checks occur at traversal boundaries and cannot interrupt a single Python/C operation while it is executing.
- Input symlinks explicitly supplied by the caller are followed; the caller is responsible for selecting the intended file.
- File permission semantics, antivirus behavior, Windows endpoint protection, Linux `noexec` temporary mounts, and Linux distributions other than the declared Ubuntu 22.04/glibc 2.35 baseline require platform testing.
- No fuzzing campaign, penetration test, independent security review, or packet-capture audit is claimed.
- Error messages retain file paths for CLI usability; callers should treat reports as potentially sensitive and avoid sharing them without review.

## 7. Acceptance status

Implementation and focused regression tests are present. Post-audit exact-head push and PR tests, packaging validation and both standalone builds passed on a581f699; the test matrix covered Windows and Ubuntu with Python 3.10, 3.12 and 3.14. Independent human review and owner acceptance remain open; M10-F is not independently signed off.
