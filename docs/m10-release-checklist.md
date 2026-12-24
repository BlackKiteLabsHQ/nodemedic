# NodeMedic v0.2 Release Hardening Checklist

**Milestone:** M10
**Status:** Candidate checklist; the previously recorded a581f699 verification is historical. Follow-up parser, scanner and standalone-bundle corrections are awaiting exact-head CI and artifact verification. No release is authorised by this document.
**Official distribution:** GitHub Releases only. PyPI remains deferred.

## 1. Candidate identity

- [ ] PR #10 accepted and merged after all required reviews.
- [ ] Final main-branch commit SHA recorded.
- [ ] Version `0.2.0` and release tag target verified.
- [ ] Release notes reviewed against shipped behavior and known limitations.
- [ ] No unapproved changes to the v0.1.0 tag or release.

## 2. CI and package verification

- [ ] Tests pass on Ubuntu and Windows for Python 3.10, 3.12 and 3.14.
- [ ] Packaging validation passes on Ubuntu and Windows for Python 3.10, 3.12 and 3.14.
- [ ] Wheel and sdist metadata, contents, hashes and clean-venv installs are verified.
- [ ] Exact-head performance benchmark artifacts are retained and reviewed.
- [ ] Markdown/link checks are run and their exact tools/results recorded.

## 3. Standalone binary verification

- [ ] Windows x86-64 executable builds and runs without Python on PATH; the standalone CLI contract smoke test passes.
- [ ] Linux x86-64 executable builds on Ubuntu 22.04 and runs in an Ubuntu 22.04 container with no Python and `--network none`; the standalone CLI contract smoke test passes.
- [ ] Each bundle contains NodeMedic `LICENSE`, Python and PyInstaller licence notices, CycloneDX SBOM, `BUILD-INFO.txt`, `PERFORMANCE.json` and `SHA256SUMS.txt`.
- [ ] Generated CycloneDX 1.6 SBOM validates against the official JSON schema in both platform jobs.
- [ ] Checksums verify against every file in each bundle.
- [ ] Binary size, first-invocation latency, 20,000-node analysis time and peak working set/RSS are reviewed.
- [x] Antivirus/signing and supported-platform limitations are described accurately.
- [x] No ComfyUI, model, checkpoint, custom-node or user-environment content is bundled.

## 4. Security, compatibility and validation

- [ ] M10-A findings register is reconciled to originating evidence and owner-approved dispositions.
- [x] Saved UI compatibility claims match the tested fixtures and version evidence.
- [x] API prompt JSON remains rejected and documented as deferred to v0.3.
- [x] JSON report and diagnostic compatibility tests pass on the exact candidate.
- [ ] Parser limits, stack-depth regression, incremental scanner entry/time budgets, symlink handling and atomic report output tests pass.
- [x] Standalone measurement helper tests pass for Linux process-specific RSS and Windows peak working set.
- [ ] Offline behavior evidence and residual security limitations are reviewed.
- [ ] Independent human review is completed and all findings are dispositioned.
- [ ] The validation report is updated with exact-head CI URLs, artifact names and reviewer sign-off.
- [ ] No unsupported accuracy, runtime-compatibility or universal-platform claims remain.

## 5. Release documentation and rollback

- [x] README, PLAN, roadmap, support matrix, usage instructions and known limitations match the candidate.
- [ ] Release notes identify changes, compatibility policy, deferred features and limitations.
- [x] [Candidate support matrix](m10-support-matrix.md) matches exact-head test and binary evidence.
- [ ] [Draft v0.2.0 release notes](release-notes-v0.2.0-draft.md) are reviewed and approved.
- [ ] Build and recovery instructions are tested from a clean checkout.
- [x] Rollback plan: retain the prior v0.1.0 release and tag; if v0.2.0 is defective, withdraw or mark the v0.2.0 release as superseded, publish a corrected patch release only after review, and do not move or rewrite the v0.1.0 tag.
- [x] No database migrations or user-workflow modifications are introduced; users can return to the prior binary/source release without modifying workflow files.

## 6. Explicit owner approval gates

The following require separate explicit owner approval:
- [ ] Merge PR #10.
- [ ] Create the `v0.2.0` tag.
- [ ] Publish the GitHub Release.
- [ ] Attach Windows/Linux binary assets and checksums to the release.
- [ ] Announce the release.

Passing CI or completing this checklist does not itself authorise any of those actions.
