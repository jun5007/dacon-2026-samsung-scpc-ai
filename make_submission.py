from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from harness import FinalHarness, discover_data_dir, load_json, load_jsonl, run_harness
from run_dev import validate_payload


def write_submission_csv(payload: dict[str, Any], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["submission"])
        writer.writerow([json.dumps(payload, ensure_ascii=False, separators=(",", ":"))])


def next_numbered_submission_path(root: Path) -> Path:
    existing = []
    for path in root.glob("submission_*.csv"):
        match = path.stem.removeprefix("submission_")
        if match.isdigit():
            existing.append(int(match))
    number = max(existing, default=0) + 1
    return root / f"submission_{number:03d}.csv"


def validate_schema(payload: dict[str, Any], schema_path: Path) -> None:
    schema = load_json(schema_path)
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(payload), key=lambda e: list(e.path))
    if errors:
        first = errors[0]
        loc = ".".join(str(p) for p in first.path)
        raise ValueError(f"schema validation failed at {loc}: {first.message}")


def validate_written_csv(path: Path, expected_answer_count: int) -> None:
    csv.field_size_limit(sys.maxsize)
    with path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 1:
        raise ValueError(f"submission.csv must have exactly one data row, got {len(rows)}")
    if list(rows[0].keys()) != ["submission"]:
        raise ValueError(f"submission.csv columns must be ['submission'], got {list(rows[0].keys())}")
    payload = json.loads(rows[0]["submission"])
    if len(payload.get("answers", {})) != expected_answer_count:
        raise ValueError("answer count changed after CSV round-trip")


def main() -> None:
    root = Path.cwd()
    data_dir = discover_data_dir(root)
    screening_tasks = load_jsonl(data_dir / "screening_tasks.jsonl")
    expected_ids = {str(task["id"]) for task in screening_tasks}

    payload = run_harness(screening_tasks, FinalHarness, harness_name="codex_scpc_rule_harness")
    validate_payload(payload, expected_ids)
    validate_schema(payload, data_dir / "submission_schema.json")

    out_path = root / "submission.csv"
    numbered_out_path = next_numbered_submission_path(root)
    write_submission_csv(payload, out_path)
    write_submission_csv(payload, numbered_out_path)
    validate_written_csv(out_path, len(screening_tasks))
    validate_written_csv(numbered_out_path, len(screening_tasks))

    print("DATA_DIR:", data_dir)
    print("wrote:", out_path)
    print("numbered:", numbered_out_path)
    print("answers:", len(payload["answers"]))
    print("schema:", payload["schema"])
    print("meta:", json.dumps(payload["meta"], ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
