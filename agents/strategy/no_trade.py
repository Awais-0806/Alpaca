"""Explicit no-trade reasoning; absence of a candidate is never silent."""

from __future__ import annotations

from dataclasses import dataclass

from core.models.market import MarketRegime, RegimeLabel


@dataclass(frozen=True, slots=True)
class NoTradeDecision:
    should_trade: bool
    reasons: tuple[str, ...]


def assess_no_trade(
    regime: MarketRegime, *, valid_contract_count: int, min_score: float | None = None
) -> NoTradeDecision:
    reasons: list[str] = []
    if regime.regime == RegimeLabel.UNCERTAIN:
        reasons.append("WEAK_REGIME")
    if valid_contract_count == 0:
        reasons.append("INSUFFICIENT_LIQUIDITY_OR_VALID_CONTRACTS")
    if min_score is not None and min_score <= 0:
        reasons.append("LOW_OPPORTUNITY_SCORE")
    return NoTradeDecision(should_trade=not reasons, reasons=tuple(reasons))
