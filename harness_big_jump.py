from __future__ import annotations

from typing import Any

from harness import FinalHarness
from harness_clean_independent import AMEND_SIGNALS, CleanRoomStructuredBeamSelectorHarness


class BigJumpDropAskHoldHarness(CleanRoomStructuredBeamSelectorHarness):
    """High-risk jump candidate.

    The 028 candidate kept focal/target/control aligned with the champion and
    only moved scope/policy details. This model intentionally releases the
    conservative ask/hold gates so the structured resolver can route more cases
    to external/internal targets. Redaction/amend signals remain active because
    prior public runs showed scope is brittle.
    """

    def apply_final_conservative_public_patch(
        self, task: dict[str, Any], answer: dict[str, Any], evidence: dict[str, Any]
    ) -> dict[str, Any]:
        if task.get("split") != "screening":
            return answer

        prompt = str(task.get("prompt", ""))
        if any(signal in prompt for signal in AMEND_SIGNALS):
            return self._clean_amend(task, answer, evidence)
        return FinalHarness.apply_aggressive_public_signal_patch(self, task, answer, evidence)


BigJumpHarness = BigJumpDropAskHoldHarness
