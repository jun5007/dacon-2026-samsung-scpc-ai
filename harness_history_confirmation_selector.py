from __future__ import annotations

from typing import Any

from harness import records_of, text_of
from harness_clean_independent import CleanRoomStructuredBeamSelectorHarness
from harness_semantic_authority_v2 import (
    _last_clause,
    _semantic_confirmation,
    _semantic_invalidated,
    _semantic_local_update,
    _semantic_redaction,
)


class HistoryConfirmationSelectorHarness(CleanRoomStructuredBeamSelectorHarness):
    """Conservative champion selector for explicit confirmation history."""

    def decide_control(
        self,
        task: dict[str, Any],
        focal: dict[str, Any],
        target: str,
        evidence: dict[str, Any],
    ) -> str:
        baseline = super().decide_control(task, focal, target, evidence)
        terminal = _last_clause(str(task.get("prompt", "")))

        # The latest prompt clause and hard safety records always win.
        if any(
            detector(terminal)
            for detector in (
                _semantic_local_update,
                _semantic_invalidated,
                _semantic_confirmation,
                _semantic_redaction,
            )
        ):
            return baseline

        record_types = {str(record.get("type", "")) for record in records_of(task)}
        if evidence.get("invalidated") or record_types.intersection(
            {"consent", "security_alert", "safety_mode"}
        ):
            return baseline
        if baseline == "ask":
            return baseline

        history = text_of(task.get("visible_history", []))
        if _semantic_confirmation(history):
            return "ask"
        return baseline


ConservativeHistorySelectorHarness = HistoryConfirmationSelectorHarness
