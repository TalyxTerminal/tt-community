# Liquidity Sweep Levels

Maps resting buy-side (`BSL` / `EQH`) and sell-side (`SSL` / `EQL`) liquidity pools from confirmed swing pivots and highlights reversal bars that wick through a level and close back inside.

## How It Works

- **Liquidity Pools**: Swing highs and lows project dotted horizontal lines forward. When a second swing forms within `eq_tol_atr * ATR(14)` of an existing pool, the level upgrades to `EQH` (Equal Highs) or `EQL` (Equal Lows) with a thicker line.
- **Bearish Sweep**: `high > level` and `close < level` triggers a solid red sweep line and an overhead `BSL Sweep` / `EQH Sweep` label.
- **Bullish Sweep**: `low < level` and `close > level` triggers a solid green sweep line and an underneath `SSL Sweep` / `EQL Sweep` label.
- **Clean Break**: If price closes decisively beyond a resting level without reclaiming it, the line retires cleanly in a faded tone with no false sweep tag.

## Usage Tips

- Sweeps of `EQH` or `EQL` levels often signal stronger stop-run reversals than isolated single-pivot sweeps.
- Hover any sweep label to inspect the exact swept level, wick extreme, and closing price.
