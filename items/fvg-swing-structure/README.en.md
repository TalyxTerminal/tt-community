# Fair Value Gap & Swing Structure

Combines three-bar price imbalance zones (Fair Value Gaps) with causal swing-pivot market structure breaks (`BOS` and `CHoCH`).

## Visual Elements

- **Bullish / Bearish FVG Boxes**: Drawn whenever a three-bar impulse leaves an open gap (`low > high[2]` or `high < low[2]`) wider than `min_gap_atr * ATR(14)`. Unfilled zones extend forward until price retraces into them; mitigated zones automatically stop and switch to a faded dashed style.
- **BOS (Break of Structure)**: Dashed horizontal line when `close` breaks a confirmed swing high or swing low in the direction of the prevailing structural bias.
- **CHoCH (Change of Character)**: Solid horizontal line when `close` breaks the opposing swing pivot, signaling a potential structural reversal.

## Usage Tips

- Look for price returning into an active FVG aligned with a fresh `BOS` or `CHoCH` break.
- Increase `min_gap_atr` (e.g. `0.4`) on noisy low timeframes to retain only high-displacement gaps.
