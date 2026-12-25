from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from harness import discover_data_dir, load_json, load_jsonl, run_harness
from harness_independent_v3 import IndependentHarnessV3
from run_dev import validate_payload


def write_submission_csv(payload: dict[str, Any], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["submission"])
        writer.writerow([json.dumps(payload, ensure_ascii=False, separators=(",", ":"))])


def main() -> None:
    root = Path.cwd()
    data_dir = discover_data_dir(root)
    tasks = load_jsonl(data_dir / "screening_tasks.jsonl")
    expected_ids = {str(task["id"]) for task in tasks}
    payload = run_harness(tasks, IndependentHarnessV3, harness_name="independent_v3_prompt_memory")
    validate_payload(payload, expected_ids)

    schema = load_json(data_dir / "submission_schema.json")
    errors = sorted(Draft202012Validator(schema).iter_errors(payload), key=lambda e: list(e.path))
    if errors:
        first = errors[0]
        raise ValueError(f"schema validation failed at {list(first.path)}: {first.message}")

    out = root / "submission_independent_v3.csv"
    write_submission_csv(payload, out)
    print("wrote:", out)
    print("answers:", len(payload["answers"]))
    print("schema:", payload["schema"])


if __name__ == "__main__":
    main()
