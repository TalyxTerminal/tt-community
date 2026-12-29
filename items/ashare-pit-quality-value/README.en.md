# A-Share PIT Quality-Value Rotation

A monthly China A-share fundamental rotation strategy demonstrating TALYX's strictly point-in-time `ctx.fundamentals` API on a liquid 15-stock CSI 300 blue-chip pool.

## Strategy Logic

On the first A-share trading session of each calendar month (`Asia/Shanghai` calendar):

1. **Point-in-Time Screening**: Reads `ctx.fundamentals.get(sym, "roe_ttm")` and `ctx.fundamentals.get(sym, "pe_ttm")` using causal filing-date availability (`knownAt <= barCloseAt`, zero lookahead, stale filings automatically decayed to `NaN`). Defaults to `filingDateMode: "statutory_lag"` so free A-share F10 history runs quickly out of the box (switchable to `strict` when full filing-date history is cached).
2. **Quality & Valuation Eligibility**: Keeps stocks with `roe_ttm >= min_roe` (default 10%) and `0 < pe_ttm <= max_pe` (default 50x).
3. **Composite Ranking**: Computes cross-sectional percentile ranks for TTM ROE (quality) and TTM earnings yield `1 / pe_ttm` (value), averages the two ranks, and selects the top `top_n` stocks at equal weight up to `invest`.
4. **A-Share Execution Discipline**: Runs strictly long-only (`shorting: "off"`), checks `ctx.portfolio.sellable_qty(sym)` before selling, and lets TALYX's CN market plugin enforce 100-share board lots, statutory sell stamp duty, and daily price-limit locks.

## Applicable Markets & Data

- Uses 15 liquid CSI 300 representative stocks (`CN:600519.SH`, `CN:601318.SH`, `CN:600036.SH`, `CN:600900.SH`, `CN:600276.SH`, `CN:600887.SH`, `CN:600309.SH`, `CN:601088.SH`, `CN:600030.SH`, `CN:601899.SH`, `CN:000858.SZ`, `CN:000333.SZ`, `CN:000651.SZ`, `CN:002415.SZ`, `CN:300750.SZ`) with `CN:000300.SH` as benchmark.
- Initial capital defaults to `1,000,000 CNY` so high-priced A-share 100-share board lots (such as Kweichow Moutai) remain cleanly tradable in an equal-weight 5-stock portfolio.
- First run automatically freezes free A-share financials, shares, and corporate actions; if local financial cache is cold, confirm the background download prompt (`autoFillFinancials`).

## Costs & Limitations

- **Survivorship bias on fixed pools**: A static 15-stock blue-chip list reflects present-day liquid leaders; for production A-share research, switch the universe to a historical CSI 300 index constituent selection (`index`) so point-in-time index membership is enforced.
- **Sector concentration**: Without explicit sector neutralization, quality-value screens can cluster in consumer staples, appliances, or financials.
