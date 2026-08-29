"""Configurable, deterministic opportunity scoring for validated candidates."""

from __future__ import annotations

from agents.strategy.scoring import score_trade
from strategies.base import StrategyContext


class OpportunityScorer:
    """Translate observable facts into the configured 0-100 score.

    Weights are policy inputs, not claims of statistical optimality. Missing
    volatility data contributes zero rather than invented information.
    """

    def score(self, candidate, ctx: StrategyContext):
        worst_spread = max((leg.contract.spread_pct for leg in candidate.legs), default=1.0)
        liquidity = max(
            0.0, min(100.0, (1.0 - worst_spread / ctx.settings.max_bid_ask_spread_pct) * 100)
        )
        risk_reward = candidate.max_profit / candidate.max_loss if candidate.max_loss > 0 else 0.0
        volatility_edge = 0.0
        if ctx.volatility and ctx.volatility.iv_to_realized_ratio is not None:
            volatility_edge = min(100.0, abs(ctx.volatility.iv_to_realized_ratio - 1.0) * 100)
        momentum = abs(ctx.regime.features.get("momentum_10d", 0.0)) * 1_000
        return score_trade(
            market_regime_signal=ctx.regime.confidence * 100,
            options_signal=100.0 if candidate.legs else 0.0,
            volatility_edge=volatility_edge,
            momentum=min(100.0, momentum),
            liquidity=liquidity,
            risk_reward=min(100.0, risk_reward * 50),
            news_catalyst=0.0,
            settings=ctx.settings,
        )
