"""Assemble standalone NodeMedic binaries with offline-use notices and provenance."""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import platform
import shutil
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
OUTPUT = DIST / "standalone"
PYINSTALLER_VERSION = importlib.metadata.version("pyinstaller")
APP_VERSION = importlib.metadata.version("nodemedic")
PYTHON_VERSION = platform.python_version()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    # The output is a fixed repository-local build directory. Refuse a symlinked
    # dist parent as well as a symlinked output, otherwise cleanup could escape
    # the checkout and recursively remove a caller-selected external directory.
    dist_is_junction = getattr(DIST, "is_junction", lambda: False)
    output_is_junction = getattr(OUTPUT, "is_junction", lambda: False)
    if DIST.is_symlink() or dist_is_junction():
        raise RuntimeError(f"Refusing to build through a symlinked or junctioned dist directory: {DIST}")
    if OUTPUT.is_symlink() or output_is_junction():
        raise RuntimeError(f"Refusing to assemble into a symlinked or junctioned output directory: {OUTPUT}")
    if OUTPUT.exists():
        if OUTPUT.resolve().parent != DIST.resolve():
            raise RuntimeError(f"Standalone output escaped the dist directory: {OUTPUT}")
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir(parents=True, exist_ok=False)
    executable_name = "nodemedic.exe" if sys.platform == "win32" else "nodemedic"
    executable = DIST / executable_name
    if not executable.is_file():
        raise FileNotFoundError(f"Expected PyInstaller output not found: {executable}")
    shutil.copy2(executable, OUTPUT / executable_name)
    shutil.copy2(DIST / "PERFORMANCE.json", OUTPUT / "PERFORMANCE.json")
    shutil.copy2(ROOT / "LICENSE", OUTPUT / "LICENSE")
    notices = OUTPUT / "THIRD_PARTY_NOTICES"
    notices.mkdir(exist_ok=True)
    shutil.copy2(ROOT / "licenses" / "PYTHON-LICENSE.txt", notices / "PYTHON-LICENSE.txt")
    shutil.copy2(ROOT / "licenses" / "PYINSTALLER-LICENSE.txt", notices / "PYINSTALLER-LICENSE.txt")

    (OUTPUT / "README.txt").write_text(
        "NodeMedic standalone offline binary\n"
        "=====================================\n\n"
        "This executable includes the Python runtime and NodeMedic's standard-library-only runtime.\n"
        "No Python installation, package installation, model, custom node, ComfyUI installation,\n"
        "network connection, or external metadata service is required to run static analysis.\n\n"
        "Run: nodemedic --help\n"
        "The executable is platform-specific and must be used on the matching operating system\n"
        "and architecture. Linux builds target the Ubuntu 22.04 (glibc 2.35) baseline.\n"
        "PyInstaller one-file mode extracts to a temporary directory; Linux temporary\n"
        "locations mounted noexec are incompatible. Configure an executable TMPDIR if\n"
        "needed. Abnormal termination may leave a temporary extraction directory.\n"
        "Review LICENSE and THIRD_PARTY_NOTICES before redistribution.\n",
        encoding="utf-8",
    )

    source_commit = os.environ.get("GITHUB_SHA", "local-unknown")
    source_epoch_value = os.environ.get("SOURCE_DATE_EPOCH") or "0"
    try:
        source_epoch = int(source_epoch_value)
    except ValueError as exc:
        raise SystemExit("SOURCE_DATE_EPOCH must be an integer Unix timestamp when set.") from exc
    sbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "serialNumber": "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, source_commit + ":" + sha256(OUTPUT / executable_name))),
        "version": 1,
        "metadata": {
            "timestamp": datetime.fromtimestamp(source_epoch, timezone.utc).isoformat(),
            "component": {
                "type": "application",
                "name": "nodemedic",
                "version": APP_VERSION,
                "licenses": [{"license": {"id": "MIT"}}],
            },
            "properties": [
                {"name": "build.python", "value": PYTHON_VERSION},
                {"name": "build.pyinstaller", "value": PYINSTALLER_VERSION},
                {"name": "build.pyinstaller_hooks_contrib", "value": importlib.metadata.version("pyinstaller-hooks-contrib")},
                {"name": "build.platform", "value": platform.platform()},
                {"name": "build.runner_image_os", "value": os.environ.get("ImageOS", "unknown")},
                {"name": "build.runner_image_version", "value": os.environ.get("ImageVersion", "unknown")},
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
                "type": "library",
                "name": "pyinstaller-hooks-contrib",
                "version": importlib.metadata.version("pyinstaller-hooks-contrib"),
                "description": "Build-time hook collection used by PyInstaller to discover and configure bundled dependencies.",
            },
            {
                "type": "application",
                "name": "PyInstaller bootloader",
                "version": PYINSTALLER_VERSION,
                "licenses": [{"license": {"name": "GPL-2.0-or-later with PyInstaller Bootloader Exception"}}],
                "description": "Build-time PyInstaller package; its bootloader is embedded in the executable. The PyInstaller license exception permits distributing executables built from the user's own source under the application's license, subject to dependencies.",
            },
        ],
    }
    (OUTPUT / "SBOM.cyclonedx.json").write_text(json.dumps(sbom, indent=2) + "\n", encoding="utf-8")

    build_info = (
        f"source_commit={os.environ.get('GITHUB_SHA', 'local-unknown')}\n"
        f"workflow={os.environ.get('GITHUB_WORKFLOW', 'local')}\n"
        f"runner_os={os.environ.get('RUNNER_OS', platform.system())}\n"
        f"runner_image_os={os.environ.get('ImageOS', 'unknown')}\n"
        f"runner_image_version={os.environ.get('ImageVersion', 'unknown')}\n"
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
