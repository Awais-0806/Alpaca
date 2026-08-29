"""Deterministic price-bar replay with an explicit no-look-ahead contract.

This is a bar-close simulation, not an options fill simulator. It only uses
observed bars for signals, and reports clearly labelled simulation metrics.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from statistics import median

from core.models.market import PriceBar


@dataclass(frozen=True, slots=True)
class ReplayTrade:
    symbol: str
    entry_time: datetime
    exit_time: datetime
    entry_price: float
    exit_price: float
    quantity: int

    @property
    def pnl(self) -> float:
        return round((self.exit_price - self.entry_price) * self.quantity, 4)


@dataclass(frozen=True, slots=True)
class ReplayReport:
    label: str
    trades: tuple[ReplayTrade, ...]
    total_pnl: float
    win_rate: float | None
    average_trade: float | None
    median_trade: float | None
    max_drawdown: float
    profit_factor: float | None


class ReplayEngine:
    """Signal callbacks receive only the bars available at that timestamp."""

    def run(
        self,
        symbol: str,
        bars: list[PriceBar],
        should_enter: Callable[[tuple[PriceBar, ...]], bool],
        *,
        hold_bars: int = 1,
        quantity: int = 1,
    ) -> ReplayReport:
        if hold_bars <= 0 or quantity <= 0:
            raise ValueError("hold_bars and quantity must be positive")
        trades: list[ReplayTrade] = []
        for index in range(len(bars) - hold_bars):
            history = tuple(bars[: index + 1])
            if not should_enter(history):
                continue
            entry, exit_ = bars[index], bars[index + hold_bars]
            trades.append(
                ReplayTrade(
                    symbol, entry.timestamp, exit_.timestamp, entry.close, exit_.close, quantity
                )
            )
        pnls = [trade.pnl for trade in trades]
        gross_profit = sum(pnl for pnl in pnls if pnl > 0)
        gross_loss = abs(sum(pnl for pnl in pnls if pnl < 0))
        running, peak, max_drawdown = 0.0, 0.0, 0.0
        for pnl in pnls:
            running += pnl
            peak = max(peak, running)
            max_drawdown = max(max_drawdown, peak - running)
        return ReplayReport(
            label="SIMULATION / BACKTEST - BAR CLOSE REPLAY",
            trades=tuple(trades),
            total_pnl=round(sum(pnls), 4),
            win_rate=round(sum(pnl > 0 for pnl in pnls) / len(pnls), 4) if pnls else None,
            average_trade=round(sum(pnls) / len(pnls), 4) if pnls else None,
            median_trade=round(median(pnls), 4) if pnls else None,
            max_drawdown=round(max_drawdown, 4),
            profit_factor=round(gross_profit / gross_loss, 4) if gross_loss > 0 else None,
        )
