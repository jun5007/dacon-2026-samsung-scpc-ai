from __future__ import annotations

import json
from pathlib import Path

from harness import discover_data_dir, load_json, load_jsonl, run_harness
from harness_structured_authority_beam import StructuredAuthorityBeamHarness
from run_dev import (
    print_confusion,
    print_distributions,
    print_mismatches,
    score_dev_submission,
    validate_payload,
)


def main() -> None:
    data_dir = discover_data_dir(Path.cwd())
    dev_tasks = load_jsonl(data_dir / "dev_tasks.jsonl")
    dev_answers = load_json(data_dir / "dev_answers.json")
    print("DATA_DIR:", data_dir)
    print("dev_tasks:", len(dev_tasks))
    print("dev_answers:", len(dev_answers.get("answers", {})))

    print_distributions(dev_tasks, dev_answers["answers"])
    payload = run_harness(
        dev_tasks,
        StructuredAuthorityBeamHarness,
        harness_name="structured_authority_beam_dev",
    )
    validate_payload(payload, {str(task["id"]) for task in dev_tasks})
    report = score_dev_submission(payload, dev_answers)
    compact_report = {key: value for key, value in report.items() if key != "rows"}
    print("\n[local score]")
    print(json.dumps(compact_report, ensure_ascii=False, indent=2))
    print_confusion(payload, dev_answers)
    print_mismatches(dev_tasks, payload, dev_answers)


if __name__ == "__main__":
    main()
