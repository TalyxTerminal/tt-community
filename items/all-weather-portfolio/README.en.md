# All Weather Macro Portfolio

A code-mode Allocation implementation of Ray Dalio's classic All Weather ETF portfolio designed to balance risk exposure across four macro regimes: rising growth, falling growth, rising inflation, and falling inflation.

## Portfolio Weights

| Asset | Symbol | Default Weight | Macro Role |
| --- | --- | --- | --- |
| US Equities | `US:SPY` | `30.0%` | Growth expansion |
| Long US Treasuries (20Y+) | `US:TLT` | `40.0%` | Deflation / growth slowdown hedge |
| Intermediate US Treasuries (7–10Y) | `US:IEF` | `15.0%` | Moderate rate & credit ballast |
| Gold | `US:GLD` | `7.5%` | Monetary & tail inflation hedge |
| Broad Commodities | `US:DBC` | `7.5%` | Real inflation & supply-shock hedge |

## Implementation Notes

- Rebalances **quarterly** back to target weights, normalized cleanly to `ctx.available_budget` if any asset is temporarily locked or unavailable.
- All five target weights are declared via `q.param` so you can adjust or run parameter sweeps directly from the Quant Allocation workbench without editing code.
- Benchmarked by default against a classic `60% US:SPY / 40% US:IEF` portfolio.

## Applicable Markets & Data

- Uses free Yahoo Finance daily split-and-dividend adjusted bars for `US:SPY`, `US:TLT`, `US:IEF`, `US:GLD`, and `US:DBC`.

## Costs & Limitations

- Quarterly static rebalancing keeps annual turnover and transaction costs very low (5 bps default one-way fee).
- **Heavy nominal duration exposure**: 55% combined allocation to fixed-rate US Treasuries (`TLT` + `IEF`) creates substantial drawdown risk during rapid interest-rate tightening cycles (such as 2022) when equities and long bonds sell off together.
- Unlike institutional leveraged risk parity, this unlevered ETF proxy exhibits lower nominal return than 100% equities during prolonged equity bull markets.
