"""A transparent facade over the Risk Sentinel's quantity constraints."""

from __future__ import annotations

from dataclasses import dataclass

from core.config.settings import Settings
from risk.sizing import max_affordable_quantity


@dataclass(frozen=True, slots=True)
class SizingRecommendation:
    requested_quantity: int
    recommended_quantity: int
    maximum_quantity: int
    reason: str


class PositionSizer:
    """Recommend a quantity without overriding the Risk Sentinel's final veto."""

    def recommend(self, request, settings: Settings) -> SizingRecommendation:
        maximum = max_affordable_quantity(request, settings)
        recommended = min(request.proposed_quantity, maximum)
        if maximum == 0:
            reason = "NO_RISK_BUDGET_REMAINING"
        elif recommended < request.proposed_quantity:
            reason = "REDUCED_TO_CONFIGURED_RISK_LIMIT"
        else:
            reason = "WITHIN_CONFIGURED_RISK_LIMITS"
        return SizingRecommendation(
            requested_quantity=request.proposed_quantity,
            recommended_quantity=recommended,
            maximum_quantity=maximum,
            reason=reason,
        )
