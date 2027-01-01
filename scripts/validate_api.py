#!/usr/bin/env python3
"""Validate generated Catalog API v1 JSON files against api/v1/openapi.yaml.

Also publishes api/v1/openapi.yaml and exports api/v1/openapi.json into the
built site directory so there is a single source of truth.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator, FormatChecker

SCHEMA_MAP = {
    "catalog.json": "CatalogResponse",
    "contributions.json": "ContributionsResponse",
    "accounts.json": "AccountsOverviewResponse",
    "history.json": "HistoryResponse",
    "status.json": "StatusResponse",
}


def check_no_openapi30_nullable(node: Any, path: str = "$") -> list[str]:
    errors: list[str] = []
    if isinstance(node, dict):
        if "nullable" in node:
            errors.append(f"{path}: uses OpenAPI 3.0 'nullable'; use JSON Schema 2020-12 type array instead")
        for key, value in node.items():
            errors.extend(check_no_openapi30_nullable(value, f"{path}.{key}"))
    elif isinstance(node, list):
        for idx, item in enumerate(node):
            errors.extend(check_no_openapi30_nullable(item, f"{path}[{idx}]"))
    return errors


def check_refs_resolve(spec: dict[str, Any], node: Any, path: str = "$") -> list[str]:
    errors: list[str] = []
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str) and ref.startswith("#/"):
            target: Any = spec
            for part in ref[2:].split("/"):
                if isinstance(target, dict) and part in target:
                    target = target[part]
                else:
                    errors.append(f"{path}: unresolved $ref '{ref}'")
                    break
        for key, value in node.items():
            errors.extend(check_refs_resolve(spec, value, f"{path}.{key}"))
    elif isinstance(node, list):
        for idx, item in enumerate(node):
            errors.extend(check_refs_resolve(spec, item, f"{path}[{idx}]"))
    return errors


def validate_openapi_spec(spec: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    version = str(spec.get("openapi", ""))
    if not re.match(r"^3\.1\.\d+$", version):
        errors.append(f"Expected OpenAPI 3.1.x, got '{version}'")
    for required_key in ("info", "paths", "components"):
        if required_key not in spec:
            errors.append(f"Missing required OpenAPI field '{required_key}'")
    schemas = (spec.get("components") or {}).get("schemas") or {}
    if not schemas:
        errors.append("Missing components.schemas")

    errors.extend(check_no_openapi30_nullable(spec))
    errors.extend(check_refs_resolve(spec, spec))

    # Validate each component schema itself as valid Draft 2020-12 JSON Schema.
    for schema_name, schema_def in schemas.items():
        wrapper = {"$schema": "https://json-schema.org/draft/2020-12/schema", **schema_def, "components": spec["components"]}
        try:
            Draft202012Validator.check_schema(wrapper)
        except Exception as exc:
            errors.append(f"Invalid JSON Schema for components.schemas.{schema_name}: {exc}")

    return errors


def build_validator(spec: dict[str, Any], schema_name: str) -> Draft202012Validator:
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$ref": f"#/components/schemas/{schema_name}",
        "components": spec["components"],
    }
    return Draft202012Validator(schema, format_checker=FormatChecker())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", default="api/v1/openapi.yaml", type=Path, help="OpenAPI YAML specification path.")
    parser.add_argument("--site-dir", default="_site", type=Path, help="Built site directory.")
    parser.add_argument("--spec-only", action="store_true", help="Only validate OpenAPI spec (skip payload checks).")
    parser.add_argument("--export-spec", action="store_true", help="Copy openapi.yaml and export openapi.json to <site-dir>/api/v1/.")
    args = parser.parse_args()

    spec = yaml.safe_load(args.spec.read_text(encoding="utf-8"))
    spec_errors = validate_openapi_spec(spec)
    if spec_errors:
        for err in spec_errors:
            print(f"OpenAPI error: {err}", file=sys.stderr)
        sys.exit(1)
    print(f"OpenAPI spec OK: {args.spec} (OpenAPI {spec['openapi']}, {len(spec['components']['schemas'])} schemas)")

    api_dir = args.site_dir / "api" / "v1"
    if args.export_spec:
        api_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(args.spec, api_dir / "openapi.yaml")
        (api_dir / "openapi.json").write_text(f"{json.dumps(spec, indent=2)}\n", encoding="utf-8")
        print(f"Exported {api_dir / 'openapi.yaml'} and {api_dir / 'openapi.json'}")

    if args.spec_only:
        return

    failed = False
    validated_count = 0
    for filename, schema_name in SCHEMA_MAP.items():
        path = api_dir / filename
        if not path.is_file():
            if filename == "catalog.json":
                print(f"Missing required payload: {path}", file=sys.stderr)
                failed = True
            else:
                print(f"Skipping absent optional payload: {path}")
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        validator = build_validator(spec, schema_name)
        errs = sorted(validator.iter_errors(payload), key=lambda e: list(e.path))
        if errs:
            failed = True
            print(f"Validation failed for {path} ({schema_name}): {len(errs)} error(s)", file=sys.stderr)
            for err in errs[:15]:
                loc = ".".join(str(p) for p in err.path) or "$"
                print(f"  - {loc}: {err.message}", file=sys.stderr)
        else:
            validated_count += 1
            print(f"Valid: {path} against {schema_name}")

    if failed:
        sys.exit(1)
    print(f"All {validated_count} API payload(s) passed schema validation.")


if __name__ == "__main__":
    main()
