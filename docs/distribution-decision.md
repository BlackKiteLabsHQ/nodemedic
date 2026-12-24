# NodeMedic Distribution Decision (M8)

**Milestone:** M8 — Distribution decision and packaging readiness
**Status:** M8 complete — GitHub-only distribution selected and packaging readiness verified
**Date:** 2026-12-20
**Package:** nodemedic v0.1.0
**PR:** #8 — `feature/m8-distribution-decision-and-packaging-readiness`

## Goal

Document the distribution-channel decision for NodeMedic and verify packaging readiness, without uploading to any public package index without separate explicit authorization.

## Status notes

- The repository owner explicitly approved the GitHub-only distribution decision on 2026-12-20.
- The approval was limited to the distribution-channel decision for v0.1.0; it did not itself authorize merging this PR, attaching binary release assets, or publishing to PyPI. PR #8 was subsequently merged under the separate completion instruction after its verification gates passed. Binary assets and PyPI publication still require separate explicit authorization.
- PyPI is deferred until there is substantial demonstrated need; reconsideration requires a separate decision and explicit publication authorization.
- No artifact has been uploaded to PyPI or any package index.

### Testing environment history

**Historical (this Android/Termux host — limitations recorded, not current CI state):**
- `python3 -m venv` fails on both Python 3.10.15 and 3.14.6 (ensurepip broken).
- `readme_renderer`/`nh3` cannot build on this host, so `twine check` could not run locally.
- Local builds used `--no-isolation` because isolated venvs cannot be created.
- Local testing was limited to Android/Python 3.14.6 only.

**M8/v0.1-era CI state (GitHub Actions at the time of this decision):**
- The final M8 PR #8 head was verified by the Tests and Packaging validation workflows. Its run IDs, exact commit SHA, matrix jobs and outcomes are recorded below; those historical runs are not evidence for later M10 commits.
- The M8 matrix was ubuntu-latest + windows-latest × Python 3.10 + 3.14 (4 jobs per workflow). M10 subsequently expanded the test and packaging matrices to Python 3.10, 3.12 and 3.14; see the current [M10 support matrix](m10-support-matrix.md).
- Packaging CI performs isolated wheel and sdist builds, `twine check`, clean virtual-environment installs, module and console-script smoke tests, artifact-content inspection, and SHA-256 recording.
- Exact build-tool versions and GitHub Actions commit pins are recorded in `requirements-build.txt` and `.github/workflows/packaging.yml`.
- The artifact hashes below remain historical evidence from their explicitly identified provenance commit; they are not represented as artifacts built from any later M10 candidate head.

## Options compared

### Option A — GitHub-only distribution (selected)

Users install from the repository checkout or tag:

```bash
# From a checkout at the v0.1.0 tag
git clone https://github.com/BlackKiteLabsHQ/nodemedic.git
cd nodemedic
git checkout v0.1.0
pip install .

# Or directly from the tag
pip install git+https://github.com/BlackKiteLabsHQ/nodemedic.git@v0.1.0
```

The v0.1.0 tag and GitHub Release exist (authorized release action, completed 2026-12-20). The Release has **zero build artifacts** — it is a source/tag release only. There are no wheel or sdist files attached to the Release to download.

### Option B — PyPI publication

Upload wheel and sdist to PyPI under the name `nodemedic`. Users install with `pip install nodemedic`.

## PyPI name availability

`https://pypi.org/project/nodemedic/` returns HTTP 404 — the name `nodemedic` is available on PyPI.

## Supported Python/OS matrix

**Decided matrix:** Ubuntu + Windows × Python 3.10 and 3.14.

This was the M8/v0.1 decision matrix, reflected in the workflows at the time:

| OS | Python versions | CI-validated by packaging workflow |
|---|---|---|
| ubuntu-latest | 3.10, 3.14 | Yes — run 50672055634 |
| windows-latest | 3.10, 3.14 | Yes — run 50672055634 |

**Historical testing (outside the M8/v0.1 CI matrix):**
- Python 3.12 on Windows was tested locally during PR #6 (M6 release preparation) — the full 102-test suite passed on Windows with Python 3.10, 3.12, and 3.14, and wheel build/install/smoke tests passed on all three versions. This was local Windows testing, not CI-validated by the M8 matrix; Python 3.12 was subsequently added to the M10 CI matrix.
- macOS has never been tested.

**Still awaiting validation:** macOS (all Python versions). No scope approval has been given to add macOS to the matrix.

At the M8 decision point, CI installed the package with `pip install --no-deps .` (tests.yml) or built wheel/sdist and installed both into clean venvs (packaging.yml). Build isolation, `twine check`, and artifact hash recording were performed by the packaging workflow. The current M10 matrix and standalone binary validation are documented separately in the M10 support and validation records.

## Packaging verification

### Build artifacts

Built from clean checkout at artifact provenance commit `eb89c29` (M8 branch, M7 `6822bd7` merged). Later PR commits were independently validated by both workflows; they did not regenerate or replace the artifacts whose hashes are listed below.

**Build isolation:** This Android/Termux host cannot create isolated venvs (ensurepip broken), so local builds used `--no-isolation`. The GitHub Actions packaging workflow uses full build isolation (`python -m build --outdir dist .` without `--no-isolation`) on all four matrix jobs.

Toolchain (local): Python 3.14.6, pip 26.3.1, build 1.6.1.
Build command (CI): `python -m build --outdir dist .` (isolated, on GitHub Actions runners).

**Build provenance:** The artifacts and hashes below were produced by packaging run [`50672055634`](https://github.com/BlackKiteLabsHQ/nodemedic/actions/runs/50672055634) at commit `eb89c29`. Subsequent PR heads were independently validated by both workflows. Those runs verify their respective source commits; they do not change the provenance of the hashes below. The packaging workflow (`packaging.yml`) rebuilds from the triggering commit on every push and pull request and retains the resulting artifacts and hashes as workflow artifacts.

### Verified artifact SHA-256 hashes (CI run 50672055634)

All hashes below were retrieved from CI workflow artifacts and verified byte-for-byte against the downloaded artifacts:

| OS | Python | Artifact | SHA-256 |
|---|---|---|---|
| ubuntu-latest | 3.10 | `nodemedic-0.1.0-py3-none-any.whl` | `a4f05986d995acd7d9d7a31e650b46769954c735eb77c9f9e7e7be3abc22d8a8` |
| ubuntu-latest | 3.10 | `nodemedic-0.1.0.tar.gz` | `e2144476518798662dfd523974dc63875b2c8589b08a249de8accb77bcb28c58` |
| ubuntu-latest | 3.14 | `nodemedic-0.1.0-py3-none-any.whl` | `ea5e740f0fcb862215ba367beb2f113bb0843923fcf17144ae4ce8b58981498f` |
| ubuntu-latest | 3.14 | `nodemedic-0.1.0.tar.gz` | `9c7ebec4bc490c80856c136e732679f5b9a839dac3526a6a9424d5d4c2f0905a` |
| windows-latest | 3.10 | `nodemedic-0.1.0-py3-none-any.whl` | `e64dde69512f846caf1ff2c1945b4974b8b6ba57f2a1ae4f03965971cf186d20` |
| windows-latest | 3.10 | `nodemedic-0.1.0.tar.gz` | `87425183096eb08e7798605ab57a245525f4f0a66e9c5b919d51f77fe135c1f0` |
| windows-latest | 3.14 | `nodemedic-0.1.0-py3-none-any.whl` | `5e48f635d206a86aaa8c357375597f08badf8f4ab7ff96ff18fd820f82df5d0c` |
| windows-latest | 3.14 | `nodemedic-0.1.0.tar.gz` | `83b0021def7737d67dbbaef297669fc0067c660224fff4e573446171fb15cd8e` |

### Metadata consistency

| Field | Wheel (METADATA) | Sdist (PKG-INFO) | Consistent |
|---|---|---|---|
| Name | nodemedic | nodemedic | Yes |
| Version | 0.1.0 | 0.1.0 | Yes |
| License | MIT | MIT | Yes |
| Requires-Python | >=3.10 | >=3.10 | Yes |
| Description-Content-Type | text/markdown | text/markdown | Yes |

### Artifact contents

Wheel contains: all `nodemedic/` modules, `dist-info/METADATA`, `WHEEL`, `entry_points.txt`, `top_level.txt`, `licenses/LICENSE`.

Sdist contains: `LICENSE`, `PKG-INFO`, `README.md`, `pyproject.toml`, `setup.cfg`, `MANIFEST.in`, `src/nodemedic/` modules. Tests and `build/` are excluded via `MANIFEST.in`.

**Known minor issue:** `src/nodemedic.egg-info/SOURCES.txt` is auto-generated by setuptools during sdist creation and cannot be fully excluded via `MANIFEST.in` (setuptools regenerates it after manifest processing). This is a small build-artifact file that does not affect functionality.

### Metadata validation

`twine check` could not run on this Android host because `readme_renderer` (and its `nh3` Rust dependency) cannot build here. It **did** run and pass on all four CI matrix jobs in run `50672055634` (GitHub runners have pre-built `readme_renderer`/`nh3` wheels). Equivalent local validation also performed:
- `pkginfo` parsed both METADATA and PKG-INFO successfully
- All required fields present: Name, Version, Summary, License-Expression, Requires-Python, Description-Content-Type
- README long description present and valid Markdown
- Entry point declared: `nodemedic = nodemedic.cli:main`

### Isolated install smoke tests

Fresh virtual environments **could not be created** on this Android/Termux host (ensurepip broken on both Python 3.10.15 and 3.14.6). Local smoke tests used `--target` directory installation instead.

**CI validation (authoritative — run 50672055634):**
Clean virtual environments were created on all four matrix jobs (ubuntu-latest/windows-latest × Python 3.10/3.14). Both wheel and sdist were installed into clean venvs with `--no-deps`, and the following smoke tests passed on all 4 jobs:

- Module invocation: `python -m nodemedic --version` → `nodemedic 0.1.0`
- Module invocation: `python -m nodemedic check tests/fixtures/workflows/valid/known_working.json` → exit 0
- Console-script entry point: `nodemedic --version` → `nodemedic 0.1.0`
- Console-script entry point: `nodemedic check tests/fixtures/workflows/valid/known_working.json` → exit 0

**Local validation (this host, `--target` installation):**
```
python3 -m nodemedic --version
nodemedic 0.1.0

python3 -m nodemedic check tests/fixtures/workflows/valid/known_working.json
No workflow issues detected.
exit=0
```
Both wheel and sdist installed successfully into isolated `--target` directories; same smoke tests pass.

## Corrections to v0.1.0 Release and documentation

1. **Release body claim about Python 3.12:** The published v0.1.0 Release body states Windows validation on Python 3.10 and 3.14; it does not claim Python 3.12 validation. Separately, PR #6 records historical local Windows testing on Python 3.10, 3.12, and 3.14, with all 102 tests passing and wheel build/install/smoke tests on those versions. The M8-era CI matrix covered Python 3.10 and 3.14; M10 later extended `.github/workflows/tests.yml` and `.github/workflows/packaging.yml` to Python 3.10, 3.12 and 3.14.
2. **Release assets:** The v0.1.0 Release has zero build artifacts — it is a source/tag release only. There are no wheel or sdist files attached to the Release to download. GitHub-only distribution instructions direct users to install from the checkout or tag, not to download artifacts from the Release.
3. **Build commit and PR verification:** The artifact-producing commit is `eb89c29` (run `50672055634`). Earlier PR head `64b805d` was verified by runs `50672751720` (tests) and `50672751735` (packaging); it is historical, not the final PR head. Final PR head `e6e51bc` passed tests run `50675754083` and packaging run `50675754089` (4 jobs each). PR #8 was merged to `main` as squash commit `bc57b5b2e011fc6080c0afc66865842458dd520293de171e2d1ff1ce845a0549`. Artifact hashes remain associated with `eb89c29`.
4. **Artifact hashes:** Previous hashes were from a local pre-`MANIFEST.in` build; corrected to post-`MANIFEST.in` CI-verified hashes from run 50672055634.

## Gaps against roadmap.md M8 acceptance criteria

| Criterion | Status |
|---|---|
| Decision record documents options, trade-offs, selected channel, rationale | ✅ |
| Package metadata and version consistent across project files and artifacts | ✅ |
| Clean builds produce valid wheel and sdist | ✅ (CI run 50672055634, isolated build) |
| Artifact contents, metadata, README rendering, license inclusion checked | ✅ (`twine check` passed on CI; `pkginfo` local equivalent) |
| `twine check` or equivalent check passes | ✅ (CI run 50672055634, all 4 jobs) |
| Clean artifact installation and CLI smoke tests pass | ✅ (CI run 50672055634, all 4 jobs, both module and entry-point invocation) |
| Tested artifact hashes recorded | ✅ (8 SHA-256 hashes from CI, all verified) |
| GitHub release procedure documents least-privilege access, tag integrity, CI gates, provenance, recovery and correction handling | ✅ (procedure documented; not exercised by this milestone) |
| If PyPI rejected, reason and GitHub workflow documented | ✅ |

**Out-of-scope validation:**
- macOS is not tested; the approved M8/v0.1 support matrix was Ubuntu and Windows on Python 3.10 and 3.14; the M10 candidate adds Python 3.12 for v0.2. No scope approval was given to add macOS.
- No remaining M8 acceptance-criteria gaps. The distribution decision was approved by the repository owner on 2026-12-20.

The distribution decision is approved. M8 completion criteria are satisfied: the GitHub-only decision is approved, the release procedure and pinned build toolchain are documented, and the final implementation commit passed all four Tests jobs and all four Packaging validation jobs on the Ubuntu/Windows × Python 3.10/3.14 matrix. The current v0.1.0 Release remains source/tag-only.

## Build reproducibility and toolchain policy

- Build frontend, pip, wheel, twine and setuptools versions are exact-pinned in `requirements-build.txt`; the isolated PEP 517 build requirement pins the same setuptools version in `pyproject.toml`.
- GitHub Actions used by the packaging workflow are pinned to full commit SHAs, with corresponding upstream release tags retained in comments.
- CI records the source commit, runner, Python, pip and installed build-tool versions in `BUILD-INFO.txt`, retained alongside wheel/sdist artifacts. SHA-256 hashes cover the wheel and sdist and are associated with that source commit and workflow run.
- This policy provides controlled, auditable build inputs and artifact provenance. It does not claim byte-for-byte reproducibility across different runner images or operating systems; hosted runner images and system libraries can change. Re-run the complete matrix for every source or toolchain change.
- Toolchain updates require a reviewed change to the exact pins, successful Tests and Packaging workflows on the supported matrix, and updated provenance records. Do not update build tools automatically in release jobs.

## Decision

**Approved decision: Option A — GitHub-only distribution for v0.1.0.**

Approved by the repository owner on 2026-12-20. PyPI is deferred until there is substantial demonstrated need.

Rationale:
1. v0.1.0 is already tagged and released on GitHub; users can install from the tag or checkout.
2. PyPI publication (Option B) requires establishing publishing identity, account recovery, provenance controls, and maintainer succession — none of which are in place yet.
3. No public upload to PyPI is authorized at this time. A separate explicit authorization is required before any PyPI publication.
4. The project is local-first and offline; GitHub Releases assets align with that model better than a package index that implies ongoing network dependency.

**PyPI remains available as a future option.** If PyPI publication is later authorized, the prerequisites below must be met first.

## GitHub Releases operating procedure (selected distribution channel)

This is the supported release path for the approved GitHub-only strategy. It documents the process; it does not authorize a new release, binary-asset upload, tag movement, or PyPI publication.

1. **Release authorization and ownership:** A repository maintainer with the minimum GitHub permission required to create a Release performs the operation. A second maintainer reviews the release checklist and source commit where staffing permits. Confirm the repository's actual branch/ruleset and release permissions before each release; this document does not assert that branch protection or two-person enforcement is currently configured.
2. **Source selection:** Release only a reviewed commit already present on `main`. Confirm the intended version, clean CI results for that exact commit, and that the Tests and Packaging validation workflows passed on the release source. Do not release from a feature branch.
3. **Tag integrity:** Verify that the version tag is new and that its target is the approved `main` commit. Never move, force-update, or silently reuse a published version tag. Record the full source commit SHA in the release record.
4. **Artifact integrity:** Build wheel and sdist using the pinned toolchain and workflow. Retain workflow artifacts, build information, and SHA-256 hashes tied to the exact source commit. Verify any artifact selected for distribution against its recorded hash. Attach binaries only when separately and explicitly authorized for that release.
5. **Release creation:** Create GitHub Release notes that identify the version, source tag/commit, supported Python/platform matrix, installation route, verification evidence, and known limitations. For the current v0.1.0 release, keep the existing source/tag-only state; do not add binary assets under the M8 distribution-decision approval alone.
6. **Post-release verification:** Independently inspect the tag target and Release page, confirm the published notes and any specifically authorized assets, compare asset hashes, and test the documented installation route. Record the verification outcome.
7. **Defective release recovery:** Do not rewrite a published tag or replace an artifact in place. Mark the defective GitHub Release prominently as superseded in its release notes, publish a corrected release under a new version/tag after fresh authorization and CI, and link the replacement from the old Release. Do not delete or move the original tag. Preserve the original source commit and incident trail.
8. **Access and account recovery:** Keep release capability limited to maintainers who need it; review access when maintainers change. Maintain at least two organization owners for organization/account recovery where the organization supports that arrangement. Store recovery instructions outside the repository and never store credentials or recovery codes in source control. Verify actual ownership and recovery contacts periodically.

## Publishing controls (for any future publication)

If PyPI publication is later authorized, the following controls apply:

1. **Least-privilege publishing:** Use PyPI Trusted Publishing (OIDC) via GitHub Actions, scoped to this repository only. No long-lived PyPI API tokens stored anywhere.
2. **Provenance:** Attach SLSA provenance to published artifacts via GitHub Releases / PyPI trusted publishing.
3. **Integrity:** Record SHA-256 hashes of all artifacts before publication; verify hashes match after download.
4. **Ownership:** Publishing identity must be a team/organization account, not an individual personal account. At least two maintainers must have owner access.
5. **Account recovery:** Documented recovery procedure for the publishing account, stored separately from credentials.
6. **Maintainer succession:** Documented process for transferring publishing rights if current maintainers become unavailable.
7. **No credentials in repo:** Never commit PyPI tokens, API keys, or passwords to this repository.
8. **Explicit authorization:** Each publication requires a separate explicit authorization (issue, PR, or direct instruction) naming the exact version and channel.

## Go/no-go gate

The repository owner has approved GitHub-only distribution for v0.1.0. M8 packaging readiness and CI gates are complete. The existing v0.1.0 GitHub Release remains a source/tag release with no attached wheel or sdist assets. Attaching binary assets or publishing to PyPI are separate actions requiring explicit authorization.

## Open questions

- macOS build and install testing not yet performed (no scope approval to add to matrix).
- If substantial demand later justifies PyPI, reassess publishing-account ownership, recovery, provenance, and maintainer succession before seeking separate authorization.
- Is there a preferred maintainer succession process?
