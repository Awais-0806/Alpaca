# Day 3 Quantitative Engine

## Deterministic decision path

`Price bars -> regime classifier -> volatility analysis -> contract quality -> strategy selector -> score/sizing -> Risk Sentinel -> no trade or execution gate`

The Risk Sentinel remains the final deterministic veto. Neither this engine nor an LLM may bypass it.

## Regime thresholds

The classifier in `agents/regime/classifier.py` uses 20/50-day SMA trend, a 20-day EMA, 14-day RSI and ATR, 20-day annualized realized volatility, and 10-day momentum. It requires at least 51 bars.

- High volatility: annualized realized volatility >= 35%.
- Range: absolute 20/50 SMA spread < 1% and ATR/price < 1.2%.
- Low volatility: realized volatility <= 12% and trend spread < 2%.
- Bullish/Bearish: at least three of four directional votes (price/SMA structure, RSI, momentum, trend spread).
- Otherwise: `UNCERTAIN`.

These are transparent starting parameters, not optimized claims.

## Volatility and data honesty

`VolatilityEngine` calculates 20-observation annualized realized volatility, median available chain IV, IV/realized-volatility ratio, and a 30-day one-standard-deviation expected move. IV rank is `None` unless explicit IV history is provided; the engine records `IV_RANK_UNAVAILABLE_NO_HISTORY` rather than fabricating a rank.

## Option quality and opportunity score

The existing validator rejects expired, stale, low-volume, low-open-interest, invalid-price, and wide-spread contracts. `OptionQualityFilter` turns those findings into stable machine-readable rejection codes.

`OpportunityScorer` uses the existing configurable weight map in `Settings`: market regime 25%, options signal 20%, volatility relationship 15%, momentum 15%, liquidity 10%, risk/reward 10%, and news catalyst 5%. These weights are inputs to be calibrated on an adequate replay dataset; they are not a claim of optimality.

## Sizing, risk, and no-trade

`PositionSizer` exposes the maximum affordable quantity constrained by buying power, per-trade risk, total portfolio risk, and single-underlying concentration. `RiskSentinel` independently makes the final approve, reduce-size, reject, or emergency-halt decision.

`NO_TRADE` is explicit for uncertain regimes, empty/invalid chains, and no valid strategy candidate. The pipeline journals this result with machine-readable reasons and `NO_ORDER_NO_TRADE`.

## Replay limits

`ReplayEngine` supplies a signal callback only with bars known at the decision timestamp and enters/exits using observed bar closes. Results are labelled `SIMULATION / BACKTEST - BAR CLOSE REPLAY`: no option fills, live performance, probabilities, or profitability claims are inferred. `compare_strategies` reports descriptive strategy metrics only after a reproducible dataset and replay policy are supplied.
