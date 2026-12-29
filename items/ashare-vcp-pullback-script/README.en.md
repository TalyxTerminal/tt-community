# A-Share VCP Low-Volume Pullback (Python Script)

A stateful Python **script** screener for China A-shares (`CN`) that detects Volatility Contraction Pattern (VCP) setups pulling back quietly toward the 20-day moving average inside an established medium-term uptrend.

## Screening Conditions

1. **Universe Hygiene**: Skips ST and halted A-shares (`s.st`, `s.halted`) and guards against missing or short price histories (`>= 120` finite daily bars).
2. **Medium-Term Bullish Alignment**: `SMA20 > SMA60 > SMA120`, with `SMA60` higher than 10 trading days earlier and latest close holding above `SMA60`.
3. **Volatility Contraction (10D vs. Prior 30D)**:
   - Recent 10-day daily return standard deviation is below **75%** of the prior 30-day window (`vol_contraction < 0.75`).
   - Recent 10-day normalized high-low range is below **80%** of the prior 30-day range.
4. **3-Day Low-Volume Pullback to SMA20**:
   - Recent 3-day average volume is below **75%** of the 20-day average and lower than the preceding 7-day average, with latest volume below the 20-day average.
   - Latest close sits within **-3% to +4%** of `SMA20` and below the 10-day high (confirming an actual pullback rather than an extended spike).

## Custom Output Columns

The script emits three diagnostic columns per matched instrument and sorts by `vol_contraction` ascending (tightest contraction first):

- `vol_contraction`: 10-day return volatility divided by prior 30-day volatility.
- `vol_ratio_3d`: 3-day average volume divided by 20-day average volume.
- `dist_sma20_pct`: Percentage distance from latest close to `SMA20`.

## Safety & Execution

- Importing this item into TALYX performs static AST inspection only (`SCREEN = {...}` header validation) with zero code execution.
- When you run the screen, TALYX executes `screen(m)` inside an isolated Python worker subprocess.
