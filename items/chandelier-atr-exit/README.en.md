# Chandelier ATR Exit

A volatility-adaptive trailing stop that hangs below the rolling highest price during uptrends and above the rolling lowest price during downtrends, ratcheting only in the direction of the trend.

## Formula

- **Long Stop**: `max(highest(src, length) - mult * ATR(atr_length), prev_long_stop)` while `close[1] > prev_long_stop`.
- **Short Stop**: `min(lowest(src, length) + mult * ATR(atr_length), prev_short_stop)` while `close[1] < prev_short_stop`.
- **Regime Flip**: Closing below the active long stop flips to bearish (`Sell`); closing above the active short stop flips to bullish (`Buy`).

## Usage Tips

- Use `mult = 3.0` as a balanced trend-following exit; lower to `2.0` for tighter profit locking or raise to `3.5–4.0` on volatile crypto pairs.
- Setting `use_close = false` anchors stops to candle wicks for wider breathing room.
