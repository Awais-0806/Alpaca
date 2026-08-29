"""Strategy-level metrics for labelled simulation/backtest output only."""

from __future__ import annotations

from dataclasses import dataclass
from statistics import median

from simulation.replay import ReplayTrade


@dataclass(frozen=True, slots=True)
class StrategyPerformance:
    strategy: str
    trade_count: int
    win_rate: float | None
    average_pnl: float | None
    median_pnl: float | None
    max_drawdown: float
    profit_factor: float | None
    average_holding_days: float | None
    rejection_rate: float | None


def compare_strategies(
    trades_by_strategy: dict[str, list[ReplayTrade]],
    *,
    rejected_by_strategy: dict[str, int] | None = None,
) -> tuple[StrategyPerformance, ...]:
    """Return descriptive replay metrics without claiming live performance."""
    rejected_by_strategy = rejected_by_strategy or {}
    performances: list[StrategyPerformance] = []
    for strategy in sorted(set(trades_by_strategy) | set(rejected_by_strategy)):
        trades = trades_by_strategy.get(strategy, [])
        pnls = [trade.pnl for trade in trades]
        gross_profit = sum(pnl for pnl in pnls if pnl > 0)
        gross_loss = abs(sum(pnl for pnl in pnls if pnl < 0))
        running = peak = max_drawdown = 0.0
        for pnl in pnls:
            running += pnl
            peak = max(peak, running)
            max_drawdown = max(max_drawdown, peak - running)
        rejected = rejected_by_strategy.get(strategy, 0)
        attempted = len(trades) + rejected
        holding_days = [
            (trade.exit_time - trade.entry_time).total_seconds() / 86_400 for trade in trades
        ]
        performances.append(
            StrategyPerformance(
                strategy=strategy,
                trade_count=len(trades),
                win_rate=round(sum(pnl > 0 for pnl in pnls) / len(pnls), 4) if pnls else None,
                average_pnl=round(sum(pnls) / len(pnls), 4) if pnls else None,
                median_pnl=round(median(pnls), 4) if pnls else None,
                max_drawdown=round(max_drawdown, 4),
                profit_factor=round(gross_profit / gross_loss, 4) if gross_loss else None,
                average_holding_days=(
                    round(sum(holding_days) / len(holding_days), 4) if holding_days else None
                ),
                rejection_rate=round(rejected / attempted, 4) if attempted else None,
            )
        )
    return tuple(performances)
