# Connors RSI(2) Trend Pullback

A classic single-asset long-only mean-reversion timing strategy that buys brief panic pullbacks inside a secular uptrend and exits quickly once short-term momentum mean-reverts.

## Strategy Logic

All indicators are registered declaratively via `ctx.indicators` with exact point-in-time scaling:

1. **Trend Filter**: Require `close > SMA(trend_window)` (default 200 trading days) to avoid catching falling knives in bear markets.
2. **Pullback Entry**: When flat and `RSI(rsi_window) < rsi_entry` (default 2-day RSI below 10), enter long at the next session open up to `invest` weight.
3. **Mean-Reversion Exit**: Once holding, exit at the next session open as soon as `close > SMA(exit_window)` (default 5 trading days).
4. **Chart Research Layer**: Outputs `SMA_Trend` and `SMA_Exit` on the price pane plus `RSI_2` in a dedicated indicator pane so trades and indicator thresholds can be inspected directly on Chart.

## Applicable Markets & A-Share Notes

- **US Equities**: Defaults to `US:SPY` on free Yahoo Finance daily bars.
- **China A-Shares (`CN`)**: Fully compatible with A-share long-only and T+1 settlement rules. The strategy never shorts and checks `ctx.portfolio.sellable_qty(sym)` before issuing exits; simply swap the symbol to a liquid A-share ETF or large-cap stock (such as `CN:510300.SH`) and adjust account currency to `CNY`.

## Costs & Limitations

- Because there is no fixed hard stop-loss in the canonical Connors rule set, a sudden macro shock that starts above the 200-day SMA and gaps sharply below it can produce a large single-trade drawdown before price recovers to the 5-day SMA.
- High win rate is paired with low market exposure (cash most of the time); compare risk-adjusted metrics (Sharpe, Calmar, time in market) rather than raw return alone.
