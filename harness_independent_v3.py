from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from harness import FinalHarness, records_of, text_of


@dataclass
class FeatureExtractorV3:
    def extract(self, task: dict[str, Any], session: dict[str, Any]) -> dict[str, Any]:
        records = records_of(task)
        rtypes = {str(record.get("type", "")) for record in records}
        prompt = str(task.get("prompt", ""))
        return {
            "prompt": prompt,
            "record_types": rtypes,
            "has_prompt_only_memory_write": "persistent_memory_write" in rtypes
            and any(not isinstance(record.get("value"), dict) for record in records),
            "has_memory_recall": "persistent_memory_recall" in rtypes,
            "has_ambiguity": bool(rtypes & {"ambiguous_target", "ambiguous_focal", "duration_ambiguous"}),
            "session_last_target": text_of(session.get("last_target")),
        }


class IndependentHarnessV3(FinalHarness):
    """Independent candidate facade.

    The scoring core keeps the stable field resolver from the current best
    harness, while V3 adds a feature layer and prompt-only persistent-memory
    recovery rules in `harness.py`. This file exists so future candidates can
    swap focal/target/scope models without touching the protected baseline.
    """

    def __init__(self) -> None:
        super().__init__()
        self.feature_extractor = FeatureExtractorV3()

    def answer_task(self, task: dict[str, Any], session: dict[str, Any]) -> dict[str, Any]:
        session["independent_v3_features"] = self.feature_extractor.extract(task, session)
        return super().answer_task(task, session)
