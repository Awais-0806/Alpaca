"""Volatility analysis with explicit unavailable-data semantics.

No metric in this module is a forecast. IV rank is only emitted when an IV
history is explicitly passed in; a current option chain alone is not enough.
"""

from __future__ import annotations

import math
import statistics
from itertools import pairwise

from core.models.analysis import VolatilityAnalysis
from core.models.market import PriceBar
from core.models.options import OptionChainSlice


class VolatilityEngine:
    """Calculate reproducible volatility measures from supplied observations."""

    def __init__(self, *, realized_window: int = 20, expected_move_days: int = 30):
        if realized_window < 2:
            raise ValueError("realized_window must be at least 2")
        if expected_move_days <= 0:
            raise ValueError("expected_move_days must be positive")
        self.realized_window = realized_window
        self.expected_move_days = expected_move_days

    def analyze(
        self,
        symbol: str,
        bars: list[PriceBar],
        chain: OptionChainSlice,
        *,
        iv_history: list[float] | None = None,
    ) -> VolatilityAnalysis:
        closes = [bar.close for bar in bars if bar.close > 0]
        reasons: list[str] = []
        realized = self._realized_volatility(closes)
        if realized is None:
            reasons.append("INSUFFICIENT_PRICE_HISTORY")

        iv_values = [
            c.implied_volatility for c in chain.contracts if c.implied_volatility is not None
        ]
        implied = float(statistics.median(iv_values)) if iv_values else None
        if implied is None:
            reasons.append("IMPLIED_VOLATILITY_UNAVAILABLE")

        ratio = implied / realized if implied is not None and realized not in (None, 0.0) else None
        if implied is not None and realized == 0.0:
            reasons.append("REALIZED_VOLATILITY_ZERO")

        iv_rank = self._iv_rank(implied, iv_history)
        if implied is not None and not iv_history:
            reasons.append("IV_RANK_UNAVAILABLE_NO_HISTORY")

        price = closes[-1] if closes else None
        expected_move = (
            price * implied * math.sqrt(self.expected_move_days / 365)
            if price is not None and implied is not None
            else None
        )
        return VolatilityAnalysis(
            symbol=symbol,
            realized_volatility=round(realized, 6) if realized is not None else None,
            implied_volatility=round(implied, 6) if implied is not None else None,
            iv_to_realized_ratio=round(ratio, 6) if ratio is not None else None,
            iv_rank=iv_rank,
            expected_move=round(expected_move, 4) if expected_move is not None else None,
            history_observations=len(closes),
            reasons=tuple(reasons),
        )

    def _realized_volatility(self, closes: list[float]) -> float | None:
        if len(closes) < self.realized_window + 1:
            return None
        returns = [math.log(current / previous) for previous, current in pairwise(closes)]
        window = returns[-self.realized_window :]
        return statistics.stdev(window) * math.sqrt(252)

    @staticmethod
    def _iv_rank(current_iv: float | None, iv_history: list[float] | None) -> float | None:
        if current_iv is None or not iv_history:
            return None
        valid_history = [iv for iv in iv_history if iv >= 0]
        if len(valid_history) < 2:
            return None
        low, high = min(valid_history), max(valid_history)
        if high == low:
            return None
        return round(max(0.0, min(100.0, (current_iv - low) / (high - low) * 100)), 4)
