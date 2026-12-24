"""Exercise the standalone executable's CLI and filesystem contract."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import subprocess
import tempfile
from pathlib import Path


APP_VERSION = importlib.metadata.version('nodemedic')


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def invoke(binary: Path, arguments: list[str], cwd: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(binary), *arguments],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        check=False,
    )


def require(condition: bool, message: str, result: subprocess.CompletedProcess[str] | None = None) -> None:
    if condition:
        return
    if result is not None:
        message += f"\nexit={result.returncode}\nstdout={result.stdout}\nstderr={result.stderr}"
    raise SystemExit(message)


def verify_bundle_manifest(bundle_dir: Path) -> None:
    """Require exact, safe, hash-valid coverage of every bundle file."""
    is_junction = getattr(bundle_dir, "is_junction", lambda: False)
    if bundle_dir.is_symlink() or is_junction():
        raise SystemExit("Standalone bundle directory must not be a symlink or junction.")
    manifest = bundle_dir / "SHA256SUMS.txt"
    if not manifest.is_file() or manifest.is_symlink():
        raise SystemExit("Standalone SHA256SUMS.txt is missing or unsafe.")

    expected: dict[str, str] = {}
    for line_number, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
        if not line:
            continue
        if len(line) < 67 or line[64:66] != "  ":
            raise SystemExit(f"Malformed checksum manifest line {line_number}.")
        digest, relative = line[:64], line[66:]
        if (
            len(digest) != 64
            or any(char not in "0123456789abcdefABCDEF" for char in digest)
            or not relative
            or "\\" in relative
            or "\x00" in relative
            or ":" in relative  # Reject Windows drive prefixes and alternate data streams.
            or relative.startswith("/")
            or any(
                part in ("", ".", "..")
                or part.endswith((".", " "))
                or part.split(".", 1)[0].upper() in {
                    "CON", "PRN", "AUX", "NUL",
                    *(f"COM{i}" for i in range(1, 10)),
                    *(f"LPT{i}" for i in range(1, 10)),
                }
                for part in relative.split("/")
            )
            or relative in expected
        ):
            raise SystemExit(f"Unsafe or duplicate checksum manifest entry on line {line_number}.")
        expected[relative] = digest.lower()

    actual: set[str] = set()
    for path in bundle_dir.rglob("*"):
        if path.is_symlink():
            raise SystemExit(f"Symlink is not permitted in standalone bundle: {path}")
        if path.is_file() and path != manifest:
            actual.add(path.relative_to(bundle_dir).as_posix())
    if actual != set(expected):
        missing = sorted(actual - set(expected))
        unexpected = sorted(set(expected) - actual)
        raise SystemExit(
            f"Checksum manifest coverage mismatch; unlisted={missing}, missing_files={unexpected}"
        )
    required = {
        "LICENSE",
        "README.txt",
        "PERFORMANCE.json",
        "SBOM.cyclonedx.json",
        "BUILD-INFO.txt",
        "THIRD_PARTY_NOTICES/PYTHON-LICENSE.txt",
        "THIRD_PARTY_NOTICES/PYINSTALLER-LICENSE.txt",
    }
    if not required.issubset(actual):
        raise SystemExit(
            f"Standalone bundle is missing required files: {sorted(required - actual)}"
        )
    for relative, expected_digest in expected.items():
        path = bundle_dir.joinpath(*relative.split("/"))
        if not path.is_file() or sha256(path) != expected_digest:
            raise SystemExit(f"Checksum mismatch: {relative}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path)
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)
    require(binary.is_file(), f"Standalone executable is not a file: {binary}")
    bundle_dir = binary.parent / "standalone"
    if not bundle_dir.is_dir():
        bundle_dir = binary.parent
    bundled_executable = bundle_dir / binary.name
    require(
        bundled_executable.is_file() and not bundled_executable.is_symlink(),
        f"Standalone bundle does not contain its executable: {bundled_executable}",
    )
    verify_bundle_manifest(bundle_dir)

    env = os.environ.copy()
    env.pop("PYTHONHOME", None)
    env.pop("PYTHONPATH", None)
    if os.name == "nt":
        env["PATH"] = str(Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32")
    else:
        env["PATH"] = ""

    with tempfile.TemporaryDirectory(prefix="NodeMedic binary smoke ü ") as temp:
        root = Path(temp)
        inputs = root / "inputs with spaces ü"
        inputs.mkdir()
        clean = inputs / "clean workflow ü.json"
        clean_document = {"nodes": [], "links": [], "metadata": {"smoke": True}}
        clean.write_text(json.dumps(clean_document), encoding="utf-8")
        original_hash = sha256(clean)

        help_result = invoke(binary, ["--help"], root, env)
        require(help_result.returncode == 0 and "check" in help_result.stdout and "scan" in help_result.stdout, "CLI help smoke test failed", help_result)

        version = invoke(binary, ["--version"], root, env)
        require(version.returncode == 0 and f"nodemedic {APP_VERSION}" in version.stdout, "Version smoke test failed", version)

        absolute = invoke(binary, ["check", str(clean)], root, env)
        require(absolute.returncode == 0, "Absolute Unicode/spaced-path check failed", absolute)

        relative_path = clean.relative_to(root).as_posix()
        relative = invoke(binary, ["check", relative_path], root, env)
        require(relative.returncode == 0, "Relative-path check failed", relative)

        report_path = root / "report output ü with spaces.json"
        report = invoke(binary, ["check", str(clean), "--format", "json", "--output", str(report_path)], root, env)
        require(report.returncode == 0 and report_path.is_file(), "JSON report output failed", report)
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        require(payload.get("format") == "saved_ui_workflow", "JSON report has unexpected format")
        require(payload.get("analysis_status") == "completed", "JSON report has unexpected analysis status")

        alias_input = inputs / "output alias workflow.json"
        alias_input.write_text(json.dumps(clean_document), encoding="utf-8")
        alias_hash = sha256(alias_input)
        alias = invoke(binary, ["check", str(alias_input), "--format", "json", "--output", str(alias_input)], root, env)
        require(alias.returncode == 3, "Input/output alias was not rejected with exit code 3", alias)
        require(sha256(alias_input) == alias_hash, "Input/output alias check modified the source file")

        clean.chmod(0o444)
        read_only = invoke(binary, ["check", str(clean)], root, env)
        require(read_only.returncode == 0, "Read-only input check failed", read_only)
        require(sha256(clean) == original_hash, "Read-only input changed during CLI checks")

        invalid = inputs / "invalid json ü.json"
        invalid.write_text("{", encoding="utf-8")
        invalid_result = invoke(binary, ["check", str(invalid), "--format", "json"], root, env)
        require(invalid_result.returncode == 3, "Invalid JSON did not return exit code 3", invalid_result)
        invalid_payload = json.loads(invalid_result.stdout)
        require(invalid_payload.get("analysis_status") == "failed", "Invalid JSON report is not marked failed")

        broken = inputs / "broken link.json"
        broken.write_text(json.dumps({
            "nodes": [{"id": 1, "type": "SmokeNode", "inputs": [], "outputs": []}],
            "links": [[1, 1, 0, 999, 0, "test"]],
        }), encoding="utf-8")
        broken_result = invoke(binary, ["check", str(broken)], root, env)
        require(broken_result.returncode == 1, "Workflow structural error did not return exit code 1", broken_result)

        large = inputs / "large metadata workflow.json"
        large.write_text(json.dumps({"nodes": [], "links": [], "metadata": list(range(10_000))}), encoding="utf-8")
        large_result = invoke(binary, ["check", str(large)], root, env)
        require(large_result.returncode == 0, "Large-file smoke test failed", large_result)

        scan_dir = root / "batch scan folder ü"
        scan_dir.mkdir()
        (scan_dir / "valid workflow.json").write_text(json.dumps(clean_document), encoding="utf-8")
        (scan_dir / "invalid workflow.json").write_text("{", encoding="utf-8")
        scan_result = invoke(binary, ["scan", str(scan_dir), "--format", "json"], root, env)
        require(scan_result.returncode == 3, "Batch scan did not preserve input-error exit code 3", scan_result)
        scan_payload = json.loads(scan_result.stdout)
        require(scan_payload.get("summary", {}).get("total_files") == 2, "Batch scan report has unexpected file count")

        require(sha256(clean) == original_hash, "Read-only input hash changed")
        require(sha256(alias_input) == alias_hash, "Input/output alias source hash changed")

    print("Standalone CLI smoke tests passed: help/version, restricted PATH, check/scan commands, Unicode/spaced absolute and relative paths, JSON output, input/output alias rejection, read-only input, exit codes 1/3, and large input.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
