# Minervini Trend Template

A vectorized **formula** screener implementing Mark Minervini's Stage-2 Trend Template to isolate equities already established in institutional uptrends.

## Formula Breakdown

```python
close > sma(close, 50)
and sma(close, 50) > sma(close, 150)
and sma(close, 150) > sma(close, 200)
and sma(close, 200) > ref(sma(close, 200), 20)
and close >= 1.30 * lowest(low, 252)
and close >= 0.75 * highest(high, 252)
and rank(change(close, 126)) >= 0.70
and not halted
```

- **Moving Average Alignment**: Price trades above the 50-day SMA, with `SMA50 > SMA150 > SMA200`.
- **Rising Long-Term Trend**: The 200-day SMA is strictly above its level 20 trading days earlier.
- **52-Week Positioning**: Price is at least 30% off its 252-day low and within 25% of its 252-day high.
- **Relative Strength**: Cross-sectional 6-month (`126`-bar) return percentile ranks in the top 30% (`>= 0.70`).
- **Output**: Sorted by 6-month RS percentile descending and grouped by `industry`.

## Using Across US & A-Shares

- Default scope is `US` equities (`1d`).
- To run on **A-shares (`CN`)**, switch the scope market to `CN` after importing and optionally append `and not st` to exclude ST stocks.
- For tighter leadership filtering, raise `rank(change(close, 126)) >= 0.80` or add a liquidity floor such as `and turnover >= 5000000`.

## Notes

- All indicator calls (`sma`, `highest`, `lowest`, `change`) automatically use split-adjusted series inside TALYX Market Screener.
- Requires at least 260 daily bars per instrument so the 252-day range and shifted 200-day SMA evaluate cleanly.
