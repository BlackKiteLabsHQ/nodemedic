"""Validate generated CycloneDX SBOM JSON against the official schema."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from jsonschema import Draft7Validator


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sbom", required=True, type=Path)
    parser.add_argument("--schema", required=True, type=Path)
    args = parser.parse_args()

    schema = json.loads(args.schema.read_text(encoding="utf-8"))
    bom = json.loads(args.sbom.read_text(encoding="utf-8"))
    Draft7Validator.check_schema(schema)
    errors = sorted(
        Draft7Validator(schema, format_checker=Draft7Validator.FORMAT_CHECKER).iter_errors(bom),
        key=lambda error: tuple(str(part) for part in error.absolute_path),
    )
    if errors:
        for error in errors:
            location = "/".join(str(part) for part in error.absolute_path) or "<root>"
            print(f"{location}: {error.message}")
        raise SystemExit(f"SBOM schema validation failed with {len(errors)} error(s).")
    if bom.get("bomFormat") != "CycloneDX" or bom.get("specVersion") != "1.6":
        raise SystemExit("SBOM does not declare CycloneDX 1.6.")
    print(f"Validated {args.sbom} against CycloneDX 1.6 schema.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
