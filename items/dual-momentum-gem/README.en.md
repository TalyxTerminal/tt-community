# Global Equities Dual Momentum (GEM)

A clean multi-file reference implementation of Gary Antonacci's Global Equities Momentum (GEM) rotation strategy using TALYX's native `Strategy` protocol.

## Strategy Logic

On the first trading session of each calendar month, the strategy computes strictly causal point-in-time trailing total returns (`ctx.history.closes`, dynamically adjusted for splits and dividends) over `lookback_bars` trading days:

1. **Relative Momentum**: Compare US equities (`US:SPY`) against international equities (`US:VEU`) and select the stronger performer.
2. **Absolute Momentum Filter**: Compare the winning equity ETF's trailing return against short-term US Treasuries (`US:SHY`).
3. **Allocation**:
   - If the winning equity ETF outperforms `US:SHY`, allocate `target_weight` to that equity ETF.
   - Otherwise, rotate defensively into US Aggregate Bonds (`US:AGG`).

## Project Structure

This item demonstrates how to split reusable research logic across multiple project files:

- `main.py` — Strategy entry point (`DualMomentumGEM`) handling calendar scheduling, plotting, logging, and order rebalancing.
- `momentum.py` — Parameter declarations (`q.param`) and pure momentum calculation/selection helpers.

## Applicable Markets & Data

- Designed for liquid US-listed ETFs via free Yahoo Finance daily bars (`US:SPY`, `US:VEU`, `US:SHY`, `US:AGG`).
- Requires at least `lookback_bars + 1` trading days of history before the first rebalance fires.

## Costs & Limitations

- Low monthly turnover keeps transaction costs modest under default US equity commission and 2 bps half-spread assumptions.
- **Whipsaw risk**: Sharp V-shaped selloffs and rapid recoveries can trigger late exits into `US:AGG` and delayed re-entry into equities.
- **Rate-shock regimes**: In simultaneous equity-and-bond drawdowns (such as 2022), `US:AGG` carries duration risk; users may test substituting a shorter-duration Treasury ETF such as `US:IEF` or `US:SHY`.
