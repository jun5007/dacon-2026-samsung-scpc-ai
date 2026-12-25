from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from harness import discover_data_dir, load_json, load_jsonl, run_harness
from harness_authority_extension_selector import AuthorityExtensionSelectorHarness
from run_dev import validate_payload


OUT_NAME = "submission_035_authority_extension_selector.csv"


def _write(payload: dict[str, Any], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["submission"])
        writer.writerow(
            [json.dumps(payload, ensure_ascii=False, separators=(",", ":"))]
        )


def main() -> None:
    root = Path.cwd()
    data_dir = discover_data_dir(root)
    tasks = load_jsonl(data_dir / "screening_tasks.jsonl")
    payload = run_harness(
        tasks,
        AuthorityExtensionSelectorHarness,
        harness_name="authority_extension_selector",
    )
    validate_payload(payload, {str(task["id"]) for task in tasks})
    schema = load_json(data_dir / "submission_schema.json")
    errors = list(Draft202012Validator(schema).iter_errors(payload))
    if errors:
        raise ValueError(errors[0].message)
    _write(payload, root / OUT_NAME)
    print("wrote:", root / OUT_NAME)
    print("answers:", len(payload["answers"]))


if __name__ == "__main__":
    main()
