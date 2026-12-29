# Perpetual Trend with Funding Crowding Filter

A single-asset crypto perpetual strategy that trades medium-term EMA trends on `binance:BTC/USDT:USDT` while using real settled 8-hour funding rates (`ctx.funding_rate`) to prevent chasing overcrowded moves and automatically trim carry drag.

## Strategy Logic

1. **Trend Structure**: Tracks `EMA(fast_ema)` (default 24 bars = 4 days) vs `EMA(slow_ema)` (default 96 bars = 16 days) on 4-hour bars, requiring price confirmation on the same side of the slow EMA.
2. **Graduated Funding Crowding Filter**:
   - Reads the latest strictly causal settled funding rate via `ctx.funding_rate(sym)` and converts it to basis points per 8-hour settlement.
   - **Normal regime**: Holds full `base_weight` in the trend direction.
   - **Caution regime** (adverse funding at or above `caution_funding_bps`, default 2 bps / 8h): Scales target exposure down to 70% of `base_weight`.
   - **Extreme crowding** (adverse funding at or above `extreme_funding_bps`, default 5 bps / 8h): Blocks fresh entries in the crowded direction and trims any open position down to `base_weight * crowded_scale`.
3. **Turnover Deadband**: Applies an 8% exposure deadband to avoid unnecessary taker fees on minor position drift.
4. **Chart Research Layer**: Plots `EMA_Fast` and `EMA_Slow` on the price pane plus `Funding_8h_bps` and `Target_Exposure` on sub-panes.

## Applicable Markets & Data

- Built for USDT-margined linear perpetual contracts (`binance:BTC/USDT:USDT` default, or `binance:ETH/USDT:USDT`, `okx:BTC/USDT:USDT`).
- Uses free Binance 4-hour OHLCV bars and settled 8-hour funding history (`costs.funding = true`).

## Costs & Limitations

- Real bidirectional funding settlement, 0.05% taker fee, and 1 bps half-spread are enabled in run defaults.
- **Persistent bull blow-offs**: In parabolic rallies where funding stays above 5 bps for weeks while price keeps climbing, the crowding filter intentionally sacrifices upside tail gains in exchange for avoiding late-cycle leverage flushes.
