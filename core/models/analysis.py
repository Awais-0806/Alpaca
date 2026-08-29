"""Structured, deterministic analysis artifacts used by the Day 3 quant engine."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class VolatilityAnalysis:
    """Volatility facts only; unavailable metrics are represented by ``None``.

    ``iv_rank`` is intentionally optional. It cannot be inferred from a single
    option-chain snapshot, so this project never fabricates it when IV history
    has not been supplied.
    """

    symbol: str
    realized_volatility: float | None
    implied_volatility: float | None
    iv_to_realized_ratio: float | None
    iv_rank: float | None
    expected_move: float | None
    history_observations: int
    reasons: tuple[str, ...] = ()

    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "realized_volatility": self.realized_volatility,
            "implied_volatility": self.implied_volatility,
            "iv_to_realized_ratio": self.iv_to_realized_ratio,
            "iv_rank": self.iv_rank,
            "expected_move": self.expected_move,
            "history_observations": self.history_observations,
            "reasons": list(self.reasons),
        }


@dataclass(frozen=True, slots=True)
class ContractQualityAssessment:
    """Machine-readable quality result for a contract before strategy use."""

    contract_symbol: str
    accepted: bool
    rejection_codes: tuple[str, ...]
    details: tuple[str, ...]
