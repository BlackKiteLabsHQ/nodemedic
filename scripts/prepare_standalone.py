"""Assemble standalone NodeMedic binaries with offline-use notices and provenance."""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import platform
import shutil
import sys
import sysconfig
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
OUTPUT = DIST / "standalone"
PYINSTALLER_VERSION = importlib.metadata.version("pyinstaller")
PYTHON_VERSION = platform.python_version()


def find_python_license() -> Path:
    candidates = [
        Path(sys.base_prefix) / "LICENSE.txt",
        Path(sys.base_prefix) / "LICENSE",
        Path(sys.base_prefix) / "LICENSE.md",
        Path(sys.executable).resolve().parent / "LICENSE.txt",
        Path(sys.executable).resolve().parent / "LICENSE",
        Path(sysconfig.get_path("stdlib")).parent / "LICENSE.txt",
        Path(sysconfig.get_path("stdlib")).parent / "LICENSE",
        Path("/usr/share/doc") / f"python{sys.version_info.major}.{sys.version_info.minor}" / "copyright",
    ]
    for candidate in candidates:
        if candidate.is_file() and candidate.stat().st_size > 0:
            return candidate
    raise RuntimeError("Could not locate the Python runtime license text; refusing to package without it.")


def find_pyinstaller_license() -> Path:
    distribution = importlib.metadata.distribution("pyinstaller")
    for item in distribution.files or ():
        name = Path(str(item)).name.lower()
        if name in {"license", "license.txt", "copying", "copying.txt"}:
            candidate = Path(distribution.locate_file(item))
            if candidate.is_file() and candidate.stat().st_size > 0:
                return candidate
    raise RuntimeError("Could not locate the PyInstaller license text.")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    executable_name = "nodemedic.exe" if sys.platform == "win32" else "nodemedic"
    executable = DIST / executable_name
    if not executable.is_file():
        raise FileNotFoundError(f"Expected PyInstaller output not found: {executable}")
    shutil.copy2(executable, OUTPUT / executable_name)
    shutil.copy2(ROOT / "LICENSE", OUTPUT / "LICENSE")
    notices = OUTPUT / "THIRD_PARTY_NOTICES"
    notices.mkdir(exist_ok=True)
    shutil.copy2(find_python_license(), notices / "PYTHON-LICENSE.txt")
    shutil.copy2(find_pyinstaller_license(), notices / "PYINSTALLER-LICENSE.txt")

    (OUTPUT / "README.txt").write_text(
        "NodeMedic standalone offline binary\n"
        "=====================================\n\n"
        "This executable includes the Python runtime and NodeMedic's standard-library-only runtime.\n"
        "No Python installation, package installation, model, custom node, ComfyUI installation,\n"
        "network connection, or external metadata service is required to run static analysis.\n\n"
        "Run: nodemedic --help\n"
        "The executable is platform-specific and must be used on the matching operating system\n"
        "and architecture. Linux builds target the Ubuntu 22.04 (glibc 2.35) baseline.\n"
        "Review LICENSE and THIRD_PARTY_NOTICES before redistribution.\n",
        encoding="utf-8",
    )

    sbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "serialNumber": f"urn:uuid:{uuid.uuid4()}",
        "version": 1,
        "metadata": {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "component": {
                "type": "application",
                "name": "nodemedic",
                "version": "0.2.0",
                "licenses": [{"license": {"id": "MIT"}}],
            },
            "properties": [
                {"name": "build.python", "value": PYTHON_VERSION},
                {"name": "build.pyinstaller", "value": PYINSTALLER_VERSION},
                {"name": "build.platform", "value": platform.platform()},
            ],
        },
        "components": [
            {
                "type": "platform",
                "name": "Python",
                "version": PYTHON_VERSION,
                "licenses": [{"license": {"id": "PSF-2.0"}}],
                "description": "Bundled Python interpreter and standard library runtime.",
            },
            {
                "type": "application",
                "name": "PyInstaller bootloader",
                "version": PYINSTALLER_VERSION,
                "licenses": [{"expression": "GPL-2.0-or-later WITH Bootloader-exception"}],
                "description": "Build-time PyInstaller package; its bootloader is embedded in the executable. The PyInstaller license exception permits distributing executables built from the user's own source under the application's license, subject to dependencies.",
            },
        ],
    }
    (OUTPUT / "SBOM.cyclonedx.json").write_text(json.dumps(sbom, indent=2) + "\n", encoding="utf-8")

    build_info = (
        f"source_commit={__import__('os').environ.get('GITHUB_SHA', 'local-unknown')}\n"
        f"workflow={__import__('os').environ.get('GITHUB_WORKFLOW', 'local')}\n"
        f"runner_os={__import__('os').environ.get('RUNNER_OS', platform.system())}\n"
        f"python={PYTHON_VERSION}\n"
        f"pyinstaller={PYINSTALLER_VERSION}\n"
        f"platform={platform.platform()}\n"
    )
    (OUTPUT / "BUILD-INFO.txt").write_text(build_info, encoding="utf-8")

    files = sorted(path for path in OUTPUT.rglob("*") if path.is_file() and path.name != "SHA256SUMS.txt")
    lines = [f"{sha256(path)}  {path.relative_to(OUTPUT).as_posix()}" for path in files]
    (OUTPUT / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
