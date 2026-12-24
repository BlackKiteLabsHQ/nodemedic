# M10-D — Standalone Binary Design and Licensing Record

**Decision:** Use PyInstaller 6.22.3 in one-file console mode for the v0.2 Windows x86-64 and Linux x86-64 deliverables.
**Post-audit status:** Both standalone targets and the expanded CLI contract test passed exact-head push and PR workflows on a581f699 (2/2 jobs for each event). Both current bundles were downloaded and inspected; all eight listed checksums matched in each bundle, both CycloneDX 1.6 SBOMs validated against the pinned schema, and both BUILD-INFO files record the exact source head. Independent review and owner approval remain separate M10 gates.

## 1. Requirements

- Run without a preinstalled Python interpreter, pip, NodeMedic package, or runtime package downloads.
- Support the same CLI commands and exit codes as the Python package.
- Build separately for each target OS; no cross-compilation assumption.
- Keep the application runtime dependency set to Python plus the standard library.
- Include the NodeMedic MIT licence, Python runtime licence, third-party notices, SBOM, source/build provenance and SHA-256 checksums.
- Do not bundle ComfyUI, models, checkpoints, custom nodes or user environments.

## 2. Packaging approach comparison

| Approach | Standalone runtime | Build characteristics | Licence / redistribution assessment | Decision |
|---|---|---|---|---|
| PyInstaller one-file | Bundles the interpreter and application dependencies into a self-contained executable | Mature Windows/Linux support; build on each target OS; one-file mode extracts to a temporary directory at startup | GPLv2-or-later with a bootloader exception permitting distribution of executables built from the user's own source under the application's licence, subject to bundled dependency licences | **Selected** |
| Nuitka standalone/one-file | Bundles the Python runtime and required dependencies; can create a one-file executable | Compiles Python modules and requires a C toolchain/build orchestration; greater build complexity for a standard-library-only CLI | AGPLv3 with a created-binaries exception; still requires review of bundled runtime and compiler-related components | Viable alternative; not selected for v0.2 |
| Python zipapp | Packages Python application code in a ZIP-based executable archive | Simple standard-library tooling | Does not bundle the Python interpreter; target machine still needs a compatible Python runtime | Rejected: fails the no-Python requirement |

The product does not need native-code compilation for performance or IP protection. PyInstaller therefore offers the smaller build-system and maintenance surface for this standard-library-only CLI. A one-file executable extracts its bundled runtime into a temporary `_MEI*` directory before launch; on Linux, a temporary filesystem mounted `noexec` is incompatible with this mode. Users in that environment must provide an execution-enabled temporary location (for example through `TMPDIR`) or use a separately approved one-folder build. A process terminated abnormally may also leave its temporary extraction directory behind. These are operational constraints, not a universal Linux compatibility claim. If endpoint protection or startup behavior proves unacceptable, reconsider Nuitka or PyInstaller one-folder mode in a separately reviewed change.

## 3. Selected build configuration

- PyInstaller: `6.22.3`.
- Community hooks: `pyinstaller-hooks-contrib 2026.11`, pinned alongside PyInstaller.
- Build Python: `3.14`.
- Windows: x86-64, built on `windows-2022`.
- Linux: x86-64, built on `ubuntu-22.04`, targeting glibc 2.35 or newer.
- Output: `nodemedic.exe` or `nodemedic`, plus notices, SBOM, build information and checksums.
- Runtime dependencies: NodeMedic and the bundled Python runtime/standard library only. PyInstaller and hooks are build-time tools; the bootloader is embedded in the executable.

PyInstaller is not a cross-compiler: Windows output is built on Windows and Linux output on Linux. Linux compatibility is bounded by the build baseline and must not be advertised as universal.

## 4. Licensing review

| Component | Role | Licence | Distribution treatment |
|---|---|---|---|
| NodeMedic | Application | MIT | Include repository `LICENSE` |
| CPython 3.14 runtime and standard library | Bundled runtime | PSF-2.0 (plus any component-specific notices carried by the distribution) | Include the upstream CPython 3.14 `LICENSE` text from the pinned `python/cpython` 3.14 source tag at `licenses/PYTHON-LICENSE.txt` |
| PyInstaller 6.22.3 bootloader | Embedded executable loader | GPL-2.0-or-later with PyInstaller bootloader exception | The exception permits distributing the generated executable under the application's licence, subject to dependencies; include the upstream `COPYING.txt` from PyInstaller v6.22.3 at `licenses/PYINSTALLER-LICENSE.txt` in the bundle |
| pyinstaller-hooks-contrib 2026.11 | Build-time hook package | Apache-2.0 OR GPL-2.0-or-later | Build-only; not included as an application runtime dependency. Record version in build metadata/SBOM tool list |

No third-party Python runtime packages are declared by NodeMedic (`dependencies = []`). The licence texts are committed from the corresponding upstream source tags, so binary assembly does not depend on runner-specific Python installation paths. This is a focused packaging review, not legal advice or a substitute for a future component-level SBOM review if runtime dependencies are added.

## 5. Automated acceptance

`.github/workflows/standalone.yml`:

- Builds independently on Ubuntu 22.04 and Windows Server 2022.
- Uses a pinned PyInstaller toolchain.
- Runs the executable with Python removed from PATH on Windows.
- Runs Linux binary smoke tests in an Ubuntu 22.04 container with `--network none`, no Python runtime and read-only mounted input.
- Exercises help/version, check/scan commands, known-good and invalid workflows, JSON report output, input/output alias rejection, read-only input, Unicode/spaced absolute and relative paths, exit codes 1/3 and a large input through `scripts/smoke_standalone.py`; the Linux container test separately verifies offline execution.
- Measures executable size, first `--version` invocation latency, and peak working set/RSS while analysing a 20,000-node synthetic workflow; records these in `PERFORMANCE.json`.
- Generates licence notices, CycloneDX SBOM, build provenance and SHA-256 checksums, including the performance record.
- Uploads workflow artifacts for review; it does not create a GitHub Release or publish assets.

A local Linux one-file build passed the extended CLI contract smoke test on Python 3.14.9/glibc 2.43; generated README, CycloneDX 1.6 SBOM declaration and bundle hashes were also inspected. This is supplemental local evidence only, not validation of the Ubuntu 22.04/glibc 2.35 baseline or Windows target. The workflow itself is not evidence of a passing build until both target jobs have completed successfully on the exact PR head. Antivirus reputation/signing, broader Windows clean-VM testing, and multiple Linux distributions remain limitations to record rather than assume away.

## 6. Reproduction

From a clean checkout with Python 3.14:

```sh
python -m pip install --no-deps .
python -m pip install --requirement requirements-standalone-build.txt
python -m PyInstaller --clean --noconfirm --onefile --console --name nodemedic --paths src --distpath dist --workpath build/pyinstaller --specpath build/pyinstaller src/nodemedic/__main__.py
python scripts/prepare_standalone.py
```

Build separately on each target operating system. For stable builds, use a fixed `PYTHONHASHSEED`, pinned tool versions, a clean checkout, and record the exact source commit and runner image. Reproducibility means another maintainer can repeat the declared process; bit-for-bit identical executable bytes have not yet been established.

## 7. References

- [PyInstaller manual](https://pyinstaller.org/en/stable/)
- [PyInstaller licence and bootloader exception](https://pyinstaller.org/en/stable/license.html)
- [PyInstaller installation and platform-specific build guidance](https://pyinstaller.org/en/stable/installation.html)
- [PyInstaller one-file extraction behavior and temporary-directory requirements](https://pyinstaller.org/en/stable/operating-mode.html)
- [Nuitka deployment modes](https://nuitka.net/tours/deployment.html)
- [Nuitka licence](https://nuitka.net/doc/download.html)
- [CPython 3.14 licence source](https://github.com/python/cpython/blob/3.14/LICENSE)
- [PyInstaller v6.22.3 licence source](https://github.com/pyinstaller/pyinstaller/blob/v6.22.3/COPYING.txt)
- [Python licence](https://docs.python.org/3/license.html)
