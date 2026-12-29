# High ROE Quality Value

A structured **conditions** screener for US equities that combines reasonable earnings valuation (`pe_ttm`) with sustained profitability (`roe_ttm`), then groups results by `industry` and ranks by `roe_ttm` descending.

## Screening Logic

1. **Reasonable Valuation**: `pe_ttm` between `0` and `18` — excludes loss-making equities while avoiding elevated earnings multiples.
2. **High Capital Efficiency**: `roe_ttm >= 0.15` — requires at least 15% trailing twelve-month return on equity (TALYX canonical financial ratios use decimal units).
3. **Peer Context**: Displays `pe_ttm`, `roe_ttm`, and `market_cap`, grouped by `industry` and sorted by `roe_ttm` descending.

## How to Use

1. Import into any workspace — the screener opens directly in **Market → Screener**.
2. Ensure local US equity quotes/bars and TTM financial statements (SEC EDGAR or Sharadar) are available.
3. Optional refinements after import:
   - Add a `market_cap >= 2000000000` condition to focus on mid- and large-cap issuers.
   - Add `debt_to_equity <= 1.5` to filter out highly leveraged ROE outliers.
   - Switch `scope.market` to `CN` or `HK` if you hold local financials for those markets.

## Caveats

- Extremely high ROE values can result from very small or negative book equity (e.g., aggressive share buybacks); inspect `pb_mrq` and `debt_to_assets` before acting.
- Cyclical businesses near peak earnings can temporarily display low `pe_ttm` and high `roe_ttm`.
