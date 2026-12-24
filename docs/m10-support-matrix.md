# NodeMedic v0.2 Candidate Support Matrix

**Status:** Candidate support declaration. Source head 098c2708432bc90ab457c5e5140b07212e0989cd0b85e723526429f0e173d94e passed exact-head push and PR CI: tests and packaging passed 6/6 each, and standalone targets passed 2/2. The test matrix covered Python 3.10, 3.12 and 3.14 on Windows and Ubuntu. Follow-up bundle validation required all documented files and verified manifest coverage/hashes. The declared support matrix remains limited to the platforms and versions below; final release qualification still requires independent human review and owner acceptance.
**Target release:** v0.2.0

## Source package

| Dimension | Candidate support | Verification boundary |
|---|---|---|
| Python | 3.10, 3.12 and 3.14 | CI matrix targets these versions; Python 3.11, 3.13 and later versions are not validated by this milestone unless added to the matrix |
| Operating systems | Windows x86-64 and Linux x86-64 | Test and packaging workflows run on GitHub-hosted Windows and Ubuntu runners |
| Runtime dependencies | Python standard library only | Project runtime dependencies are empty (`dependencies = []`) |
| macOS | Not supported as a v0.2 validation claim | Deferred to v0.3 planning |

The package metadata minimum remains Python 3.10. This is not a claim that every later Python release or operating system has been tested.

## Standalone binaries

| Artifact | Build environment | Declared target baseline | Runtime prerequisite |
|---|---|---|---|
| Windows `nodemedic.exe` | GitHub-hosted Windows Server 2022, x86-64 | Windows x86-64; exact supported Windows client/server versions remain limited to the CI validation evidence | No installed Python or pip; standard Windows system libraries |
| Linux `nodemedic` | Ubuntu 22.04, x86-64 | Ubuntu 22.04 / glibc 2.35 baseline; do not infer universal Linux support | No installed Python or pip; compatible glibc/system libraries |

No ARM64, macOS, Alpine/musl, or older-glibc binary is produced by v0.2. No cross-compilation is used. Binaries are built separately on their target operating systems. The Linux one-file executable also requires an execution-enabled temporary extraction location; a `noexec` temporary mount is incompatible unless the user configures an alternate executable temporary directory.

## ComfyUI workflow formats

- Primary input: saved ComfyUI UI workflow JSON.
- Format compatibility: seven M10 synthetic structures plus the M9 synthetic regression corpus; supplementary external samples provide exploratory static-analysis evidence, while the separate six-sample visual-open observation remains owner-reported supplementary evidence only.
- No broad version guarantee is made for every ComfyUI frontend export.
- API prompt JSON is unsupported in v0.2 and deferred to v0.3.
- Workflow execution, custom-node import/execution, model loading and runtime dependency validation are not supported.

## Offline and privacy boundaries

- Static analysis is local and read-only with respect to workflow inputs.
- No telemetry, upload, hosted analysis, external metadata service or required network access.
- Directory scans operate only on the directory explicitly supplied by the user; recursive scans do not traverse symlinked directories or include symlinked JSON files.
- The standalone Linux CI test runs the executable in a network-disabled container. Windows CI removes Python from PATH; this does not establish a Windows network-isolation test.

## Release qualification

This matrix becomes the v0.2 release support declaration only after all exact-head CI jobs and both binary artifacts pass, their checksums/notices/SBOM are inspected, and the owner accepts the evidence. Update this file if the final matrix differs.
