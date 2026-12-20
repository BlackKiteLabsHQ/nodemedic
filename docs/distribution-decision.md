# NodeMedic Distribution Decision (M8)

**Milestone:** M8 — Distribution decision and packaging readiness
**Status:** Draft — decision record, no publication authorized
**Date:** 2026-12-20
**Package:** nodemedic v0.1.0

## Goal

Document the distribution-channel decision for NodeMedic and verify packaging readiness, without uploading to any public package index without separate explicit authorization.

## Options compared

### Option A — GitHub-only distribution

Users download the wheel/sdist from GitHub Releases assets, or install directly from the repository checkout (`pip install .` or `pip install git+https://...`). The v0.1.0 tag and GitHub Release already exist (authorized release action, completed 2026-12-20).

### Option B — PyPI publication

Upload wheel and sdist to PyPI under the name `nodemedic`. Users install with `pip install nodemedic`.

## PyPI name availability

`https://pypi.org/project/nodemedic/` returns HTTP 404 — the name `nodemedic` is available on PyPI.

## Packaging verification (all passed)

### Build artifacts

Built from clean checkout at commit `6822bd7` (M7 merged, `feature/m8-distribution-decision-and-packaging-readiness` branch).

| Artifact | SHA-256 |
|---|---|
| `dist/nodemedic-0.1.0-py3-none-any.whl` | `deb72e291a53b42ef98ddc61e6a3d9ebe916e978be3280d9992a5bc94aa14f35` |
| `dist/nodemedic-0.1.0.tar.gz` | `8f8236a502e06f310394660055eb45a5061cd4760cae8ac02d90a499d5fb82c1` |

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

Sdist contains: `LICENSE`, `PKG-INFO`, `README.md`, `pyproject.toml`, `setup.cfg`, `src/nodemedic/` modules, `tests/`.

**Note:** Sdist includes `src/nodemedic.egg-info/` (build artifact) — this should be excluded in future builds via `setup.cfg`/`MANIFEST.in` if repeated releases are made.

### Metadata validation

`twine check` could not run because `readme_renderer` (and its `nh3` Rust dependency) cannot build on this host. Equivalent validation performed:
- `pkginfo` parsed both METADATA and PKG-INFO successfully
- All required fields present: Name, Version, Summary, License-Expression, Requires-Python, Description-Content-Type
- README long description present and valid Markdown
- Entry point declared: `nodemedic = nodemedic.cli:main`

### Isolated install smoke test

Installed wheel into an empty `--target` directory with `--no-deps`:

```
python3 -m nodemedic --version
nodemedic 0.1.0

python3 -m nodemedic check tests/fixtures/workflows/valid/known_working.json
No workflow issues detected.
exit=0

python3 -m nodemedic check tests/fixtures/workflows/warnings/broken_connections.json --format json
<structured JSON report with NM305 warning>
exit=0
```

## Decision

**Selected channel: Option A — GitHub-only distribution for v0.1.0.**

Rationale:
1. v0.1.0 is already tagged and released on GitHub; users can install from the tag or checkout.
2. PyPI publication (Option B) requires establishing publishing identity, account recovery, provenance controls, and maintainer succession — none of which are in place yet.
3. No public upload to PyPI is authorized at this time. A separate explicit authorization is required before any PyPI publication.
4. The project is local-first and offline; GitHub Releases assets align with that model better than a package index that implies ongoing network dependency.

**PyPI remains available as a future option.** If PyPI publication is later authorized, the prerequisites below must be met first.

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

M8 closes with this approved decision record. Actual publication (GitHub Release assets already done; PyPI TBD) is a separate action requiring explicit authorization.

## Open questions

- Should future builds exclude `src/nodemedic.egg-info/` from sdist via `MANIFEST.in` or `setup.cfg`?
- If PyPI is later selected, who owns the publishing account and what is the recovery procedure?
- Is there a preferred maintainer succession process?
