# PIT Quality-Value Composite Factor

A formula-mode fundamental composite factor demonstrating TALYX's strictly point-in-time financial fields (`$roe_ttm` and `$pe_ttm`) with zero lookahead bias.

## Factor Formula

```text
0.5 * CSRank($roe_ttm) + 0.5 * CSRank(1 / $pe_ttm)
```

- **Quality leg (`$roe_ttm`)**: Trailing 12-month return on common equity (`net_income_ttm / book_value_mrq`), aligned strictly to real filing publication timestamps (`knownAt <= barCloseAt`).
- **Value leg (`1 / $pe_ttm`)**: Trailing 12-month earnings yield (`net_income_ttm / market_cap`). Because TALYX's dynamic `$pe_ttm` returns `NaN` whenever TTM net income is non-positive, loss-making firms are cleanly excluded from the value rank rather than distorting the distribution.
- **Equal-Weight Rank Blend**: Cross-sectional percentile ranks (`CSRank`, in `[0, 1]`) put profitability and valuation on an identical scale resistant to extreme outliers.

## Evaluation Defaults

| Setting | Default | Description |
| --- | --- | --- |
| `holding` | `20` | 20-bar (monthly) holding window suited to quarterly fundamental updates. |
| `delay` | `1` | 1-bar signal-to-execution delay with `next_open_to_next_open` returns. |
| `groups` | `5` | 5 cross-sectional quantiles (3 stocks per bucket on the 15-name starter pool). |
| `portfolioMode` | `long_only` | Evaluates top-quantile net return and excess return over equal-weight benchmark. |
| `filingDateMode` | `strict` | Requires real filing timestamps; stale filings automatically decay to `NaN`. |

## Applicable Markets & Data

- **US Equities (default)**: 15 liquid large-cap stocks across sectors using free Yahoo Finance daily bars and free SEC EDGAR PIT financials/shares.
- **China A-Shares (`CN`)**: Replace the universe with liquid A-share stocks or an index constituent pool; TALYX automatically resolves free Eastmoney F10 / Baostock PIT financials and enforces CN stamp duty and price limits.

## Costs & Limitations

- **Cross-section breadth**: 15 stocks provide a fast, zero-cost demonstration of PIT quantile separation, but statistical t-statistics (Newey-West IC t-stat) are noisier on small cross-sections; expand to a broader index universe (e.g. S&P 500 or CSI 300) for institutional research.
- **Industry tilt**: Financial and asset-light tech firms structurally exhibit different ROE and P/E profiles; test enabling `neutralize: "industry"` on broader universes.
