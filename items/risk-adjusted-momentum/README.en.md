# Risk-Adjusted Skip-5 Momentum

A market-agnostic cross-sectional momentum factor that improves on raw trailing return by skipping the noisy most recent 5-bar short-term reversal window and scaling by realized volatility.

## Factor Formula

```text
CSRank((Ref($close, 5) / Ref($close, 60) - 1) / (Std($close / Ref($close, 1) - 1, 60) + 1e-6))
```

1. **Skip-5 Numerator (`Ref($close, 5) / Ref($close, 60) - 1`)**: Captures medium-term price trend from `t - 60` to `t - 5` while filtering out 1-week liquidity/mean-reversion bounce.
2. **Volatility Normalization (`Std($close / Ref($close, 1) - 1, 60) + 1e-6`)**: Penalizes erratic, lottery-like spikes and favors smooth, high-information-ratio trends (information-ratio / Sharpe-scaled momentum).
3. **Cross-Sectional Rank (`CSRank`)**: Produces clean `[0, 1]` daily ranks unaffected by market-wide volatility shifts.

## Applicable Markets & Data

- Requires only adjusted `$close` bars, making it universally runnable across US stocks, China A-shares, Hong Kong/Taiwan equities, and crypto spot or perpetual universes.
- Defaults to 15 liquid US large-cap equities on free Yahoo Finance data.

## Costs & Limitations

- **Momentum crash risk**: Sharp regime reversals after prolonged market drawdowns can cause abrupt negative returns in long-short momentum books.
- **Turnover**: 10-day holding produces moderate turnover; in A-shares or higher-fee venues, test longer holding periods (15–20 bars) and evaluate net-of-cost top-quantile spread.
