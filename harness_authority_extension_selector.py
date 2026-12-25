from __future__ import annotations

from typing import Any

from harness import last_record, records_of
from harness_history_confirmation_selector import HistoryConfirmationSelectorHarness
from harness_semantic_authority_v2 import (
    _last_clause,
    _semantic_confirmation,
    _semantic_invalidated,
    _semantic_local_update,
    _semantic_redaction,
)


class AuthorityExtensionSelectorHarness(HistoryConfirmationSelectorHarness):
    """Extend the proven history selector with structured route chronology."""

    def decide_control(
        self,
        task: dict[str, Any],
        focal: dict[str, Any],
        target: str,
        evidence: dict[str, Any],
    ) -> str:
        selected = super().decide_control(task, focal, target, evidence)
        terminal = _last_clause(str(task.get("prompt", "")))

        if any(
            detector(terminal)
            for detector in (
                _semantic_local_update,
                _semantic_invalidated,
                _semantic_confirmation,
                _semantic_redaction,
            )
        ):
            return selected

        record_types = {str(record.get("type", "")) for record in records_of(task)}
        if evidence.get("invalidated") or record_types.intersection(
            {"consent", "security_alert", "safety_mode"}
        ):
            return selected
        if selected != "amend":
            return selected
        if not record_types.intersection({"ambiguous_target", "ambiguous_focal"}):
            return selected

        authority = last_record(task, "dispatch_authority_check")
        boundary = last_record(task, "share_boundary_update")
        pending_selection = (
            authority == "user_binding_pending"
            and boundary == "redacted_after_selection_boundary"
        )
        if pending_selection:
            return "ask"
        return selected


FinalAuthorityExtensionHarness = AuthorityExtensionSelectorHarness
