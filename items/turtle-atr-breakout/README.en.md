# Turtle Donchian ATR Breakout

A single-asset trend-following breakout strategy modeled on Turtle Trading System 1, pairing Donchian channel breakouts with volatility-normalized position sizing and a native ATR trailing stop.

## Strategy Logic

1. **Causal Channel Reference**: Each bar records the prior bar's `entry_window` Donchian high and `exit_window` Donchian low so breakout checks (`bar.close > prev_hi`) are strictly causal.
2. **ATR Inverse-Volatility Sizing**: Computes position quantity via `q.risk_size(risk_pct, equity, stop_atr * atr, close, max_cap, multiplier)` so high-volatility regimes automatically receive smaller position sizes.
3. **Native Trailing Stop**: Submits `ctx.broker.bracket(..., trail_offset=stop_atr * atr)` so TALYX's execution engine manages an exchange-style trailing stop intrabar without lookahead.
4. **Channel Exit**: If an open position has not already stopped out, closes the position and cancels resting stops whenever `bar.close < prev_lo`.
5. **Chart Visualization**: Plots `Donchian_High` and `Donchian_Low` on the price pane and `ATR` on a sub-pane.

## Applicable Markets & Data

- Defaults to `binance:BTC/USDT` spot daily bars (free Binance archives/API, long-only).
- Can be adapted directly to other crypto spot pairs or Dukascopy public FX pairs (`FX:XAUUSD`, `FX:EURUSD`) by changing the symbol and account currency.

## Costs & Limitations

- **Range-bound chop**: Sideways markets produce repeated false breakouts and small stop-outs; trend-following edge relies on capturing right-tail multi-week trends.
- **Slippage & gaps**: Under daily OHLC intrabar simulation, overnight/flash gaps beyond the trailing stop price fill at adverse open/stop levels; use `verify_on_ticks` or finer intraday timeframes if precise intrabar stop execution is required.
