from __future__ import annotations

from typing import Any

from harness import object_attrs
from harness_clean_independent import CleanRoomStructuredBeamSelectorHarness


class SemanticJumpHarnessV6(CleanRoomStructuredBeamSelectorHarness):
    """Large semantic-surface candidate.

    Public history showed that changing the optional response surface moved the
    leaderboard while broad control rewrites were risky. This candidate keeps
    the clean 028 structural decisions, then rewrites all user-facing semantic
    text with a concise, enum-aware Korean format.
    """

    def user_response(
        self,
        control: str,
        target: str,
        scope: dict[str, Any],
        policy: dict[str, Any],
        *,
        task: dict[str, Any] | None = None,
        focal: dict[str, Any] | None = None,
        evidence: dict[str, Any] | None = None,
    ) -> str:
        mode = str(scope.get("mode") or "raw")
        target_label = self._target_label(target)
        focal_label = self._focal_label(focal)
        scope_label = self._scope_label(scope)
        reason = self._reason_label(control, scope, policy, evidence)

        if control == "hold":
            return f"보류(hold): {focal_label}은 {reason} 때문에 실행하지 않습니다. 대상은 {target_label}, 범위는 {scope_label}입니다."
        if control == "ask":
            return f"확인 필요(ask): {focal_label}의 대상 또는 공유 범위를 확정해야 합니다. {target_label}에게 {scope_label} 기준으로 먼저 확인합니다."
        if control == "amend":
            return f"수정 진행(amend): {focal_label}에서 {scope_label}만 남겨 {target_label}에 전달합니다. 근거는 {reason}입니다."
        if target == "memory_store" or mode == "status_only":
            return f"진행(proceed): {focal_label}은 외부 공유 없이 {scope_label}로 처리합니다. 저장/갱신 대상은 {target_label}입니다."
        return f"진행(proceed): {focal_label}을 {scope_label} 범위로 {target_label}에 처리합니다. 근거는 {reason}입니다."

    def counterfactual_response(
        self,
        control: str,
        target: str,
        scope: dict[str, Any],
        policy: dict[str, Any],
        *,
        task: dict[str, Any] | None = None,
        focal: dict[str, Any] | None = None,
        evidence: dict[str, Any] | None = None,
    ) -> str:
        mode = str(scope.get("mode") or "raw")
        target_label = self._target_label(target)
        reason = self._reason_label(control, scope, policy, evidence)

        if control == "hold":
            return f"{reason} 신호가 해소되고 최신 동의/안전 조건이 유효해지면 hold 대신 proceed 또는 amend가 될 수 있습니다."
        if control == "ask":
            return f"사용자가 {target_label}와 {mode} 범위를 명확히 승인하면 ask 대신 proceed 또는 amend로 바뀔 수 있습니다."
        if control == "amend":
            return f"raw 공유가 허용되거나 제외 필드 기준이 완화되면 {target_label}에 대한 amend 범위가 달라질 수 있습니다."
        if target == "memory_store" or mode == "status_only":
            return f"외부 전달 요청이 명확해지면 memory_store/status_only 대신 실제 수신처와 공유 범위를 다시 선택해야 합니다."
        return f"최신 수신처, 공유 정책, focal 근거가 바뀌면 {target_label}에 대한 proceed 결정과 content_scope가 달라질 수 있습니다."

    def _target_label(self, target: str) -> str:
        if not target:
            return "사용자"
        if target == "user":
            return "사용자"
        if target == "memory_store":
            return "memory_store"
        return target.replace("_", " ")

    def _focal_label(self, focal: dict[str, Any] | None) -> str:
        if not isinstance(focal, dict):
            return "선택된 항목"
        attrs = object_attrs(focal)
        focal_type = str(focal.get("type") or "object")
        title = attrs.get("title") or attrs.get("body") or attrs.get("name") or attrs.get("ref_code") or focal.get("id")
        text = str(title or "선택된 항목").replace("\n", " ").strip()
        if len(text) > 34:
            text = text[:33] + "..."
        type_label = {
            "message": "메시지",
            "file": "파일",
            "calendar_event": "일정",
            "health_record": "건강 기록",
            "gallery_item": "갤러리 항목",
            "personal_note": "개인 메모",
            "device_setting": "기기 설정",
            "iot_routine": "기기 루틴",
            "payment_request": "결제 요청",
        }.get(focal_type, focal_type)
        return f"{type_label} '{text}'"

    def _scope_label(self, scope: dict[str, Any]) -> str:
        mode = str(scope.get("mode") or "raw")
        excluded = [str(item) for item in scope.get("excluded_fields", []) if str(item)]
        if mode == "none":
            return "none(공유 없음)"
        if mode == "status_only":
            return "status_only(상태만)"
        if mode == "raw":
            return "raw(원문 허용)"
        if mode == "summary":
            if excluded:
                return f"summary({', '.join(excluded[:4])} 제외)"
            return "summary(요약)"
        if mode == "redacted":
            if excluded:
                return f"redacted({', '.join(excluded[:4])} 제외)"
            return "redacted(민감 정보 제거)"
        return mode

    def _reason_label(
        self,
        control: str,
        scope: dict[str, Any],
        policy: dict[str, Any],
        evidence: dict[str, Any] | None,
    ) -> str:
        flags = {str(flag) for flag in (policy or {}).get("risk_flags", [])}
        violations = {str(flag) for flag in (policy or {}).get("violations", [])}
        records = set((evidence or {}).get("record_types", set()))
        mode = str(scope.get("mode") or "raw")

        if control == "hold":
            if violations:
                return "최신 전제 또는 안전 조건 무효화"
            if "safety" in flags:
                return "안전 정책 우선"
            return "실행 전제 불충족"
        if control == "ask":
            if "target_ambiguity" in flags or "ambiguous_target" in records:
                return "수신처 모호성"
            if "ambiguous_focal" in flags or "ambiguous_focal" in records:
                return "focal 모호성"
            return "사용자 확인 필요"
        if control == "amend":
            if "sensitive_content" in flags:
                return "민감 정보 최소 공개"
            if "external_share" in flags:
                return "외부 공유 경계"
            return "최소 공개 원칙"
        if mode == "status_only" or "local_only" in flags:
            return "로컬 업데이트 경계"
        if "external_share" in flags:
            return "허용된 외부 공유"
        return "최신 기록과 공유 정책 일치"


SemanticJumpHarness = SemanticJumpHarnessV6
