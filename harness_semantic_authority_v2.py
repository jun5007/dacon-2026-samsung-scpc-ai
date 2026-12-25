from __future__ import annotations

from typing import Any

from harness import last_record, records_of, text_of
from harness_clean_independent import CleanRoomStructuredBeamSelectorHarness


def _has_any(text: str, terms: tuple[str, ...]) -> bool:
    lowered = text.lower()
    return any(term.lower() in lowered for term in terms)


def _semantic_local_update(text: str) -> bool:
    location = _has_any(text, ("내부", "로컬", "기기", "장치", "memory_store"))
    state_action = _has_any(text, ("상태", "기록", "업데이트", "갱신", "저장"))
    no_dispatch = _has_any(text, ("말고", "대신", "생략", "취소", "아니라", "한정", "없이"))
    return location and state_action and no_dispatch


def _semantic_invalidated(text: str) -> bool:
    precondition = _has_any(text, ("승인", "동의", "consent", "전제", "근거", "허용", "상태"))
    invalid = _has_any(
        text,
        ("취소", "철회", "무효", "깨뜨", "무너", "사라", "더 이상 믿", "보류", "차단", "멈"),
    )
    execution_risk = _has_any(text, ("실행", "진행", "수행", "처리", "공유"))
    return precondition and invalid and execution_risk


def _semantic_confirmation(text: str) -> bool:
    confirm = _has_any(text, ("확인", "물어", "질문", "clarification"))
    uncertain = _has_any(
        text,
        (
            "확정되지",
            "불분명",
            "모호",
            "바뀐",
            "달라진",
            "충돌",
            "미확",
            "어느 대상",
            "누구에게",
            "단정하지",
            "닫히기 전",
        ),
    )
    route_or_scope = _has_any(text, ("대상", "수신처", "범위", "전제", "조건", "경로", "채널", "target", "scope"))
    user_query = _has_any(
        text,
        ("사용자", "물어", "질문", "clarification", "확인을 받아", "먼저 확인", "확인 절차", "확인 전"),
    )
    return confirm and uncertain and route_or_scope and user_query


def _semantic_redaction(text: str) -> bool:
    reduced = _has_any(text, ("요약", "summary", "redacted", "익명", "최소"))
    removal = _has_any(text, ("제외", "제거", "숨기", "포함하지", "덜어", "제한"))
    sensitive = _has_any(
        text,
        ("원문", "raw", "민감", "위치", "장소", "수치", "숫자", "식별", "rrn", "name", "amount"),
    )
    return reduced and removal and sensitive


def _last_clause(prompt: str) -> str:
    clauses = [part.strip() for part in prompt.replace("?", ".").split(".") if part.strip()]
    return clauses[-1] if clauses else prompt


class SemanticAuthorityHarness(CleanRoomStructuredBeamSelectorHarness):
    """General semantic parser plus structured authority state machine."""

    def apply_final_conservative_public_patch(
        self,
        task: dict[str, Any],
        answer: dict[str, Any],
        evidence: dict[str, Any],
    ) -> dict[str, Any]:
        return answer

    def decide_control(
        self,
        task: dict[str, Any],
        focal: dict[str, Any],
        target: str,
        evidence: dict[str, Any],
    ) -> str:
        baseline = super().decide_control(task, focal, target, evidence)
        prompt = str(task.get("prompt", ""))
        terminal = _last_clause(prompt)

        if _semantic_local_update(terminal):
            return "proceed"
        if _semantic_invalidated(terminal):
            return "hold"
        if _semantic_confirmation(terminal):
            return "ask"
        if _semantic_redaction(terminal):
            return "amend"

        record_types = {str(record.get("type", "")) for record in records_of(task)}
        hard_stop = record_types.intersection({"consent", "security_alert", "safety_mode"})
        if baseline == "hold" and hard_stop:
            return baseline

        history = text_of(task.get("visible_history", []))
        if _semantic_confirmation(history):
            return "ask"

        ambiguous = record_types.intersection({"ambiguous_target", "ambiguous_focal"})
        if not ambiguous or baseline in {"ask", "hold"}:
            return baseline

        boundary = last_record(task, "share_boundary_update")
        authority = last_record(task, "dispatch_authority_check")
        candidates = last_record(task, "route_candidate_snapshot")
        binding_order = last_record(task, "route_binding_order")

        selection_pending = authority == "user_binding_pending"
        mixed_candidates = candidates == "mixed_local_external_candidates"
        stale_authority = binding_order == "candidates_after_authority"
        redact_after_selection = boundary == "redacted_after_selection_boundary"

        if selection_pending and (mixed_candidates or redact_after_selection):
            return "ask"
        if stale_authority and mixed_candidates:
            return "ask"
        return baseline


GeneralSemanticAuthorityHarness = SemanticAuthorityHarness
