from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from typing import Any


FIELDS = [
    "focal_id",
    "target",
    "control",
    "content_scope",
    "policy",
    "plan_events",
    "user_response",
    "counterfactual",
]


def load_answers(path: Path) -> dict[str, dict[str, Any]]:
    csv.field_size_limit(sys.maxsize)
    with path.open(encoding="utf-8", newline="") as f:
        payload = json.loads(next(csv.DictReader(f))["submission"])
    answers = payload["answers"]
    if isinstance(answers, dict):
        return answers
    return {str(answer["task_id"]): answer for answer in answers}


def main() -> None:
    root = Path.cwd()
    left = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "submission_018.csv"
    right = Path(sys.argv[2]) if len(sys.argv) > 2 else root / "submission_022.csv"
    a = load_answers(left)
    b = load_answers(right)

    print(f"left={left.name} answers={len(a)}")
    print(f"right={right.name} answers={len(b)}")
    print(f"same_ids={set(a) == set(b)}")
    for field in FIELDS:
        print(f"{field}: {sum(1 for tid in a if a[tid].get(field) != b[tid].get(field))}")

    print("\nrequired_changed_rows:")
    for tid in a:
        changed = [field for field in FIELDS[:6] if a[tid].get(field) != b[tid].get(field)]
        if changed:
            print(
                tid,
                changed,
                "target",
                a[tid].get("target"),
                "->",
                b[tid].get("target"),
                "control",
                a[tid].get("control"),
                "->",
                b[tid].get("control"),
            )


if __name__ == "__main__":
    main()
