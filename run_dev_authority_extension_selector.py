from __future__ import annotations

import json
from pathlib import Path

from harness import discover_data_dir, load_json, load_jsonl, run_harness
from harness_authority_extension_selector import AuthorityExtensionSelectorHarness
from run_dev import (
    print_confusion,
    print_mismatches,
    score_dev_submission,
    validate_payload,
)


def main() -> None:
    data_dir = discover_data_dir(Path.cwd())
    tasks = load_jsonl(data_dir / "dev_tasks.jsonl")
    reference = load_json(data_dir / "dev_answers.json")
    payload = run_harness(
        tasks,
        AuthorityExtensionSelectorHarness,
        harness_name="authority_extension_selector_dev",
    )
    validate_payload(payload, {str(task["id"]) for task in tasks})
    report = score_dev_submission(payload, reference)
    print(
        json.dumps(
            {key: value for key, value in report.items() if key != "rows"},
            ensure_ascii=False,
            indent=2,
        )
    )
    print_confusion(payload, reference)
    print_mismatches(tasks, payload, reference)


if __name__ == "__main__":
    main()
