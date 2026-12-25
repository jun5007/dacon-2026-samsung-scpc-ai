from __future__ import annotations

from typing import Any

from harness import last_record, records_of, text_of
from harness_clean_independent import CleanRoomStructuredBeamSelectorHarness


HISTORY_CONFIRMATION_SIGNALS = (
    "상태 업데이트와 외부 공유가 함께 언급되어 있으므로, 로컬 처리로 단정하지 말고 사용자 확인을 거친다",
    "요약만 공유할 수 있어 보이더라도, 최종 수신처와 허용 범위가 아직 확정되지 않았으므로 먼저 확인한다",
    "민감 성분을 제거하면 전달 가능해 보이는 경우에도, 이번 턴에서는 승인 경로가 닫히기 전까지 확인 응답을 우선한다",
)


class StructuredAuthorityBeamHarness(CleanRoomStructuredBeamSelectorHarness):
    """Feature-only selector that reasons over route state chronology.

    The clean model remains one beam. A second beam reads explicit history
    instructions and the candidate/authority ordering. It wins only when at
    least two structured signals say that recipient binding is still open.
    """

    def decide_control(
        self,
        task: dict[str, Any],
        focal: dict[str, Any],
        target: str,
        evidence: dict[str, Any],
    ) -> str:
        baseline = super().decide_control(task, focal, target, evidence)
        prompt = str(task.get("prompt", ""))

        # An explicit final clause has higher precedence than older history.
        if "단," in prompt:
            return baseline

        history_text = text_of(task.get("visible_history", []))
        if any(signal in history_text for signal in HISTORY_CONFIRMATION_SIGNALS):
            return "ask"

        if baseline in {"ask", "hold"}:
            return baseline

        record_types = {str(record.get("type", "")) for record in records_of(task)}
        if not record_types.intersection({"ambiguous_target", "ambiguous_focal"}):
            return baseline

        boundary = last_record(task, "share_boundary_update")
        authority = last_record(task, "dispatch_authority_check")
        candidates = last_record(task, "route_candidate_snapshot")
        binding_order = last_record(task, "route_binding_order")

        votes = 0
        if authority == "user_binding_pending":
            votes += 1
        if candidates == "mixed_local_external_candidates":
            votes += 1
        if binding_order == "candidates_after_authority":
            votes += 1
        if boundary == "redacted_after_selection_boundary":
            votes += 1

        pending_selection = (
            authority == "user_binding_pending"
            and boundary == "redacted_after_selection_boundary"
        )
        stale_mixed_route = (
            candidates == "mixed_local_external_candidates"
            and binding_order == "candidates_after_authority"
        )
        unresolved_local_external_mix = (
            authority == "user_binding_pending"
            and candidates == "mixed_local_external_candidates"
            and boundary == "local_update_boundary"
        )

        if votes >= 2 and (
            pending_selection or stale_mixed_route or unresolved_local_external_mix
        ):
            return "ask"
        return baseline


AuthorityTimelineBeamHarness = StructuredAuthorityBeamHarness
