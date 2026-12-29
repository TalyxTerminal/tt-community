# Auto RSI Divergence

Automatically scans confirmed RSI swing highs and swing lows, compares them against corresponding price highs and lows, and draws clean divergence trendlines and hoverable labels directly in the RSI subpane.

## Divergence Types

- **Regular Bullish (`Bull`)**: Price makes a lower low while RSI forms a higher low, signaling waning selling pressure.
- **Regular Bearish (`Bear`)**: Price makes a higher high while RSI forms a lower high, signaling fading upside momentum.
- **Hidden Divergences (Optional)**: When `show_hidden` is enabled, trend-continuation divergences are drawn with dashed lines (`H-Bull` / `H-Bear`).

## Notes on Confirmation

- Swing pivots confirm `pivot_right` bars after the pivot bar, ensuring zero repainting once drawn.
- Hover any `Bull` or `Bear` label to inspect exact price and RSI values at both anchor points.
