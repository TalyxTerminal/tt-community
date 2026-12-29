# Trend-Filtered Inverse-Volatility Risk Parity

A defensive multi-asset allocation that blends inverse-volatility risk parity with a long-term trend overlay, automatically shifting downtrending risk sleeves into short-term US Treasuries (`US:SHY`).

## Allocation Logic

At each monthly rebalance using strictly causal observations in `returns_window`:

1. **Inverse-Volatility Base Weights**: Computes trailing `vol_window`-day return volatility across the four risk assets (`US:SPY`, `US:QQQ`, `US:TLT`, `US:GLD`) and assigns baseline risk-balanced weights proportional to `1 / vol`.
2. **Long-Term Trend Filter**: Reconstructs each risk asset's causal cumulative wealth curve over the trailing `trend_window` bars and checks whether its current level sits above its `trend_window` simple moving average.
3. **Defensive Cash Routing**:
   - Risk assets trading above their long-term trend retain their inverse-volatility weight.
   - Risk assets trading below their long-term trend have their weight zeroed and reallocated directly into `US:SHY` (1–3 year US Treasuries).

## Applicable Markets & Data

- Defaults to `US:SPY`, `US:TLT`, `US:GLD`, `US:QQQ`, and `US:SHY` using free Yahoo Finance daily bars (`lookback = 252`).
- Notice how this design directly mitigates the 2022 equity-and-bond simultaneous selloff: when both `TLT` and `SPY`/`QQQ` fall below their 200-day averages, their combined weight shifts cleanly into low-duration `SHY`.

## Costs & Limitations

- Higher monthly turnover than static All Weather whenever assets hover near their 200-day moving average.
- **Whipsaw drag**: Sideways range-bound markets around the 200-day average can trigger repeated entries and exits into `SHY`, slightly lagging static buy-and-hold during choppy recoveries.
