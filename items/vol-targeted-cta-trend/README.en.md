# Volatility-Targeted Multi-Asset CTA Trend

A systematic multi-asset trend-following strategy that blends three moving-average horizons across equities, long Treasuries, and gold, then scales total portfolio exposure to maintain a stable 12% annualized ex-ante volatility target.

## Strategy Logic

1. **Multi-Horizon Trend Ensemble**: For each instrument (`US:SPY`, `US:QQQ`, `US:TLT`, `US:GLD`), evaluates three EMA crossovers: `(20, 60)`, `(40, 120)`, and `(60, 200)`. Each positive crossover contributes `+1/3` to the asset's trend score (`-1/3` when `allow_short` is enabled).
2. **Inverse-Volatility Pre-Weighting**: Scales each active trend signal by the inverse of its trailing `vol_window`-day annualized volatility so lower-volatility bonds and higher-volatility equities contribute comparable risk.
3. **Portfolio Covariance Volatility Targeting**: Estimates the trailing `vol_window` annualized sample covariance matrix across active assets and scales the vector of weights to hit `target_vol_pct` (default 12% annualized), subject to `max_asset_weight` and `max_gross`.
4. **Automatic Deleveraging**: When cross-asset volatility spikes or correlations rise toward 1, ex-ante portfolio volatility rises and the strategy automatically trims exposure into cash.

## Applicable Markets & Data

- Defaults to four liquid US ETFs (`US:SPY`, `US:QQQ`, `US:TLT`, `US:GLD`) using free Yahoo Finance daily bars.
- Also works on a multi-coin crypto basket (for example `binance:BTC/USDT`, `binance:ETH/USDT`, `binance:SOL/USDT`) by adjusting `target_vol_pct` and `currency` to `USDT`.

## Costs & Limitations

- Weekly rebalancing balances responsiveness against turnover; shortening `rebalance_every` increases fee drag.
- **Unlevered cap**: With `max_gross = 0.98` in a long-only cash ETF account, actual realized volatility can sit below `target_vol_pct` during quiet markets because leverage is capped at 1x.
- **Correlation spikes**: Sample covariance reacts with a lag during sudden cross-asset liquidation shocks.
