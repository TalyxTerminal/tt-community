# Low-Volatility Positive Momentum Blend

An asset-agnostic adaptive portfolio allocator inspired by Adaptive Asset Allocation: it combines absolute and relative momentum selection with inverse-volatility weighting and explicit single-asset concentration caps.

## Allocation Logic

At each monthly rebalance using strictly causal observations in `returns_window`:

1. **Skip-Recent Absolute Momentum**: Computes cumulative return over the trailing `mom_window` observations (default 126 trading days, ~6 months) while skipping the most recent `skip_recent` bars (default 5 days) to dampen short-horizon mean-reversion noise.
2. **Positive Top-Half Selection**: Discards all assets with non-positive absolute momentum and retains up to the top `top_fraction` (default 50%, i.e., up to 4 of 8 ETFs) ranked by momentum.
3. **Capped Inverse-Volatility Weighting**: Weights surviving leaders inversely to their `vol_window`-day realized volatility (`1 / std`) and applies iterative cap redistribution at `max_asset_weight` (default 40%).
4. **Cash Fallback**: When zero assets have positive momentum (broad risk-off crash), holds 100% cash cleanly until positive momentum re-emerges.

## Applicable Markets & Data

- Works on **any** multi-asset daily universe (no ticker names are hardcoded in `allocation.py`).
- Defaults to 8 liquid US ETFs spanning US equities, international equities, Treasuries, gold, and REITs (`US:SPY`, `US:QQQ`, `US:IWM`, `US:EFA`, `US:TLT`, `US:IEF`, `US:GLD`, `US:VNQ`) via free Yahoo Finance daily bars.

## Costs & Limitations

- Monthly momentum rotation carries higher turnover than static All Weather; test sensitivity to transaction fees via Allocation's built-in `cost_sensitivity` view.
- When only 1 or 2 assets exhibit positive momentum, the 40% per-asset cap deliberately leaves the unallocated remainder in cash rather than over-concentrating the portfolio.
