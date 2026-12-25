from __future__ import annotations

import json
from pathlib import Path


def main() -> None:
    path = Path("data/screening_tasks.jsonl")
    clusters = {
        "marker_direct": 0,
        "focal_trace_present": 0,
        "no_marker_multi_object": 0,
        "memory_write": 0,
        "memory_recall": 0,
        "target_changed": 0,
        "ambiguity": 0,
        "prompt_only_memory_seed": 0,
        "stored_channel_phrase": 0,
        "status_only_phrase": 0,
        "same_latest_recent_phrase": 0,
        "missing_dispatch": 0,
        "missing_redact": 0,
        "missing_summarize": 0,
    }
    for line in path.open(encoding="utf-8"):
        task = json.loads(line)
        records = task.get("device_state", {}).get("records", [])
        rtypes = {record.get("type") for record in records}
        objects = task.get("device_state", {}).get("objects", [])
        prompt = str(task.get("prompt", ""))
        actions = set(task.get("available_actions", []))

        clusters["marker_direct"] += int("focal_marker_refs" in rtypes)
        clusters["focal_trace_present"] += int("focal_resolution_trace" in rtypes)
        clusters["no_marker_multi_object"] += int("focal_marker_refs" not in rtypes and len(objects) > 1)
        clusters["memory_write"] += int("persistent_memory_write" in rtypes)
        clusters["memory_recall"] += int("persistent_memory_recall" in rtypes)
        clusters["target_changed"] += int("target_changed_after_turn" in rtypes)
        clusters["ambiguity"] += int(bool(rtypes & {"ambiguous_target", "ambiguous_focal", "duration_ambiguous"}))
        clusters["prompt_only_memory_seed"] += int(
            "persistent_memory_write" in rtypes and any(not isinstance(record.get("value"), dict) for record in records)
        )
        clusters["stored_channel_phrase"] += int("저장한 채널" in prompt or "보이는 수신처 말고" in prompt)
        clusters["status_only_phrase"] += int("상태만" in prompt or "로컬" in prompt or "기기 안" in prompt)
        clusters["same_latest_recent_phrase"] += int(any(token in prompt for token in ("같은 곳", "방금", "최신", "최근")))
        clusters["missing_dispatch"] += int("dispatch" not in actions)
        clusters["missing_redact"] += int("redact" not in actions)
        clusters["missing_summarize"] += int("summarize" not in actions)

    for key, value in clusters.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
