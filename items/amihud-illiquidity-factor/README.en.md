# Amihud 20-Day Illiquidity Factor

Implementation of Yakov Amihud's (2002) canonical illiquidity measure in TALYX's formula engine, capturing average daily absolute price movement per unit of traded currency volume.

## Factor Formula

```text
CSRank(Mean(Abs($close / Ref($close, 1) - 1) / ($amount + 1), 20))
```

- **`Abs($close / Ref($close, 1) - 1)`**: Daily absolute price return.
- **`$amount + 1`**: Daily currency trading volume (`real turnover` when reported by Market, otherwise `close * volume`), with a `+ 1` guard against zero-volume division.
- **`Mean(..., 20)` + `CSRank(...)`**: 20-bar smoothing ranked cross-sectionally into `[0, 1]`.

## Applicable Markets & Data

- **China A-Shares (default)**: Runs on 15 representative A-share stocks with CN stamp duty, ST exclusion (`excludeSt: true`), and daily price-limit enforcement enabled automatically.
- **US Equities**: Directly portable to US stock universes (`$amount` falls back cleanly to `close * volume` on Yahoo Finance daily bars).

## Costs & Limitations

- **Size correlation**: Raw Amihud illiquidity is strongly negatively correlated with market capitalization (`$size`); on large cross-sections (CSI 500 / Russell 1000), test `neutralize: "size"` or `neutralize: "industry+size"` to isolate pure liquidity premium from small-cap exposure.
- **Real-world capacity**: High-illiquidity quantiles inherently experience higher market impact and wider spreads than the flat 5 bps screening cost assumption; verify with realistic impact/volume-cap assumptions in a Strategy backtest before live use.
