from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from harness import discover_data_dir, load_json, load_jsonl, run_harness
from harness_structured_authority_beam import StructuredAuthorityBeamHarness
from run_dev import validate_payload


OUT_NAME = "submission_032_structured_authority_beam.csv"


def write_submission_csv(payload: dict[str, Any], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["submission"])
        writer.writerow([json.dumps(payload, ensure_ascii=False, separators=(",", ":"))])


def validate_schema(payload: dict[str, Any], schema_path: Path) -> None:
    schema = load_json(schema_path)
    errors = sorted(
        Draft202012Validator(schema).iter_errors(payload),
        key=lambda error: list(error.path),
    )
    if errors:
        first = errors[0]
        raise ValueError(
            f"schema validation failed at {list(first.path)}: {first.message}"
        )


def main() -> None:
    root = Path.cwd()
    data_dir = discover_data_dir(root)
    tasks = load_jsonl(data_dir / "screening_tasks.jsonl")
    expected_ids = {str(task["id"]) for task in tasks}
    payload = run_harness(
        tasks,
        StructuredAuthorityBeamHarness,
        harness_name="structured_authority_beam",
    )
    validate_payload(payload, expected_ids)
    validate_schema(payload, data_dir / "submission_schema.json")

    numbered = root / OUT_NAME
    write_submission_csv(payload, numbered)
    print("wrote:", numbered)
    print("answers:", len(payload["answers"]))
    print("schema:", payload["schema"])
    print("meta:", json.dumps(payload["meta"], ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
