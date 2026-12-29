<div align="center">

# TALYX Community

**Official open-source catalog of indicators, strategies, signals, allocations, and screeners for [TALYX](https://github.com/TalyxTerminal/TalyxTerminal).**

[![Catalog CI](https://github.com/TalyxTerminal/tt-community/actions/workflows/catalog.yml/badge.svg)](https://github.com/TalyxTerminal/tt-community/actions/workflows/catalog.yml)
[![Curated Works](https://img.shields.io/badge/curated%20works-30-ea580c)](#curated-starter-catalog-30-works)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**English** · [简体中文](README.zh-CN.md)

</div>

---

Every work in this repository is plain-text, human-auditable source code delivered straight into **TALYX → Community → Discover** with commit-pinned SHA-256 verification and zero code execution on import.

## Featured Showcase

<table>
<tr>
<td width="50%" valign="top"><a href="items/squeeze-momentum/README.en.md"><picture><source media="(prefers-color-scheme: dark)" srcset="items/squeeze-momentum/preview.webp"><source media="(prefers-color-scheme: light)" srcset="items/squeeze-momentum/preview-light.webp"><img alt="Squeeze Momentum" src="items/squeeze-momentum/preview.webp"></picture></a><br><strong><a href="items/squeeze-momentum/README.en.md">Squeeze Momentum</a></strong> · <code>Indicator</code><br><sub>Bollinger-inside-Keltner volatility compression dots paired with a four-color linear-regression momentum histogram.</sub></td>
<td width="50%" valign="top"><a href="items/dual-momentum-gem/README.en.md"><picture><source media="(prefers-color-scheme: dark)" srcset="items/dual-momentum-gem/preview.webp"><source media="(prefers-color-scheme: light)" srcset="items/dual-momentum-gem/preview-light.webp"><img alt="Global Equities Dual Momentum (GEM)" src="items/dual-momentum-gem/preview.webp"></picture></a><br><strong><a href="items/dual-momentum-gem/README.en.md">Global Equities Dual Momentum (GEM)</a></strong> · <code>Strategy</code><br><sub>Multi-file monthly ETF rotation combining 12-month relative equity momentum (SPY vs VEU) with an absolute trend filter against SHY and defensive rotation into AGG.</sub></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="items/pit-quality-value-composite/README.en.md"><picture><source media="(prefers-color-scheme: dark)" srcset="items/pit-quality-value-composite/preview.webp"><source media="(prefers-color-scheme: light)" srcset="items/pit-quality-value-composite/preview-light.webp"><img alt="PIT Quality-Value Composite Factor" src="items/pit-quality-value-composite/preview.webp"></picture></a><br><strong><a href="items/pit-quality-value-composite/README.en.md">PIT Quality-Value Composite Factor</a></strong> · <code>Signal & Factor</code><br><sub>Equal-weighted cross-sectional rank combining strictly point-in-time TTM ROE (quality) and TTM earnings yield 1 / PE (value) on a liquid 15-stock US large-cap pool.</sub></td>
<td width="50%" valign="top"><a href="items/all-weather-portfolio/README.en.md"><picture><source media="(prefers-color-scheme: dark)" srcset="items/all-weather-portfolio/preview.webp"><source media="(prefers-color-scheme: light)" srcset="items/all-weather-portfolio/preview-light.webp"><img alt="All Weather Macro Portfolio" src="items/all-weather-portfolio/preview.webp"></picture></a><br><strong><a href="items/all-weather-portfolio/README.en.md">All Weather Macro Portfolio</a></strong> · <code>Allocation</code><br><sub>Classic Ray Dalio All Weather quarterly rebalanced ETF allocation: 30% SPY, 40% TLT, 15% IEF, 7.5% GLD, and 7.5% DBC with editable target weight parameters.</sub></td>
</tr>
</table>

> Previews adapt automatically to your GitHub light / dark theme. Inside TALYX, every visual item ships paired 16:9 dark and light captures.

---

## Curated Starter Catalog (30 Works)

### Chart Indicators (14)

| Work | Domains | Summary | Source |
| --- | --- | --- | --- |
| [Squeeze Momentum](items/squeeze-momentum/README.en.md) ★ | Universal | Bollinger-inside-Keltner volatility compression dots paired with a four-color linear-regression momentum histogram. | [files/](items/squeeze-momentum/files) |
| [Auto RSI Divergence](items/auto-rsi-divergence/README.en.md) | Universal | RSI oscillator that automatically detects swing pivots and draws regular and optional hidden bullish/bearish divergence lines and labels. | [files/](items/auto-rsi-divergence/files) |
| [Chandelier ATR Exit](items/chandelier-atr-exit/README.en.md) | Universal | ATR-based trailing stop hung from rolling highest highs and lowest lows with automatic long/short regime flips. | [files/](items/chandelier-atr-exit/files) |
| [Dynamic Pivot S/R Zones](items/dynamic-pivot-sr-zones/README.en.md) | Universal | Clusters confirmed multi-swing highs and lows into adaptive horizontal support and resistance zones ranked by touch count and proximity. | [files/](items/dynamic-pivot-sr-zones/files) |
| [Fair Value Gap & Swing Structure](items/fvg-swing-structure/README.en.md) | Universal, Crypto, FX | Detects three-bar Fair Value Gaps extended until price mitigation alongside swing-pivot Break of Structure (BOS) and Change of Character (CHoCH) labels. | [files/](items/fvg-swing-structure/files) |
| [Hull Trend Ribbon](items/hull-trend-ribbon/README.en.md) | Universal | Dual Hull Moving Average (HMA and lagged HMA) forming a low-lag, green/red color-filled trend ribbon. | [files/](items/hull-trend-ribbon/files) |
| [Impulse MACD](items/impulse-macd/README.en.md) | Universal | Zero-zone filtered MACD built from high/low smoothed moving averages and a zero-lag double EMA to suppress sideways whip-saws. | [files/](items/impulse-macd/files) |
| [Liquidity Sweep Levels](items/liquidity-sweep-levels/README.en.md) | Universal, Crypto, FX | Tracks resting swing and equal high/low liquidity levels and flags wick-pierce reclaim sweep reversals. | [files/](items/liquidity-sweep-levels/files) |
| [Multi-Timeframe EMA Ribbon](items/mtf-ema-ribbon/README.en.md) | Universal | Overlays a higher-timeframe fast/medium/slow EMA trend cloud onto the current chart using non-repainting security alignment. | [files/](items/mtf-ema-ribbon/files) |
| [Opening Range Breakout](items/opening-range-breakout/README.en.md) | US, Crypto, FX | Tracks each session's opening high/low range, midpoint, 1x and 2x extension targets, and first directional breakout signals across intraday and daily charts. | [files/](items/opening-range-breakout/files) |
| [SSL Trend Channel](items/ssl-trend-channel/README.en.md) | Universal | High/low moving-average channel whose upper and lower lines cross and invert fill colors on directional trend flips. | [files/](items/ssl-trend-channel/files) |
| [Supply & Demand Order Blocks](items/supply-demand-order-blocks/README.en.md) | Universal, Crypto, FX | Projects the last opposing candle before an ATR-filtered impulsive breakout as an active Demand or Supply block with automatic retest and mitigation states. | [files/](items/supply-demand-order-blocks/files) |
| [VWAP Z-Score Bands](items/vwap-zscore-bands/README.en.md) | Universal, US, Crypto | Session-anchored VWAP centerline with +/-1, +/-2, and +/-3 volume-weighted standard deviation channels, translucent fills, and Z-score readout. | [files/](items/vwap-zscore-bands/files) |
| [WaveTrend Oscillator](items/wavetrend-oscillator/README.en.md) | Universal | Double-smoothed typical-price oscillator featuring WT1/WT2 lines, overbought/oversold zones, momentum histogram, and crossover dots. | [files/](items/wavetrend-oscillator/files) |

### Quant Strategies (6)

| Work | Domains | Summary | Source |
| --- | --- | --- | --- |
| [Global Equities Dual Momentum (GEM)](items/dual-momentum-gem/README.en.md) ★ | US | Multi-file monthly ETF rotation combining 12-month relative equity momentum (SPY vs VEU) with an absolute trend filter against SHY and defensive rotation into AGG. | [files/](items/dual-momentum-gem/files) |
| [A-Share PIT Quality-Value Rotation](items/ashare-pit-quality-value/README.en.md) | CN A-Shares | Monthly equal-weight China A-share blue-chip rotation selecting top stocks by strictly point-in-time ROE and earnings yield while respecting T+1, lot size, and long-only rules. | [files/](items/ashare-pit-quality-value/files) |
| [Connors RSI(2) Trend Pullback](items/connors-rsi2-pullback/README.en.md) | US, CN A-Shares | Long-only single-asset timing strategy that buys extreme 2-day RSI oversold pullbacks above the 200-day SMA and exits when price reclaims the 5-day SMA. | [files/](items/connors-rsi2-pullback/files) |
| [Perpetual Trend with Funding Crowding Filter](items/perp-funding-trend-filter/README.en.md) | Crypto | 4-hour BTC USDT perpetual EMA trend strategy that continuously throttles leverage and blocks crowded chases whenever real 8-hour funding rates reach extremes. | [files/](items/perp-funding-trend-filter/files) |
| [Turtle Donchian ATR Breakout](items/turtle-atr-breakout/README.en.md) | Crypto, FX | Classic 20-day Donchian high breakout with 10-day low exit, ATR inverse-volatility position sizing, native ATR trailing stop, and Chart channel overlays. | [files/](items/turtle-atr-breakout/files) |
| [Volatility-Targeted Multi-Asset CTA Trend](items/vol-targeted-cta-trend/README.en.md) | US, Crypto | Multi-horizon EMA trend ensemble across SPY, QQQ, TLT, and GLD with ex-ante covariance portfolio volatility targeting (12% annualized) and automatic deleveraging. | [files/](items/vol-targeted-cta-trend/files) |

### Signals & Factors (4)

| Work | Domains | Summary | Source |
| --- | --- | --- | --- |
| [PIT Quality-Value Composite Factor](items/pit-quality-value-composite/README.en.md) ★ | US, CN A-Shares | Equal-weighted cross-sectional rank combining strictly point-in-time TTM ROE (quality) and TTM earnings yield 1 / PE (value) on a liquid 15-stock US large-cap pool. | [files/](items/pit-quality-value-composite/files) |
| [Amihud 20-Day Illiquidity Factor](items/amihud-illiquidity-factor/README.en.md) | CN A-Shares, US | Cross-sectional rank of 20-day rolling absolute daily return divided by dollar volume ($amount), measuring price impact per unit of trading turnover. | [files/](items/amihud-illiquidity-factor/files) |
| [Perpetual Funding & Open Interest Crowding Reversal](items/perp-funding-oi-crowding/README.en.md) | Crypto | Crypto perpetual contrarian factor combining extreme funding rates ($funding_rate) and directional open interest expansion ($open_interest) to fade overcrowded positioning. | [files/](items/perp-funding-oi-crowding/files) |
| [Risk-Adjusted Skip-5 Momentum](items/risk-adjusted-momentum/README.en.md) | Universal, US, CN A-Shares, Crypto | Cross-sectional rank of 60-day momentum skipping the most recent 5-day short-term reversal window, normalized by 60-day realized daily return volatility. | [files/](items/risk-adjusted-momentum/files) |

### Asset Allocations (3)

| Work | Domains | Summary | Source |
| --- | --- | --- | --- |
| [All Weather Macro Portfolio](items/all-weather-portfolio/README.en.md) ★ | US | Classic Ray Dalio All Weather quarterly rebalanced ETF allocation: 30% SPY, 40% TLT, 15% IEF, 7.5% GLD, and 7.5% DBC with editable target weight parameters. | [files/](items/all-weather-portfolio/files) |
| [Low-Volatility Positive Momentum Blend](items/low-vol-momentum-blend/README.en.md) | Universal, US | Monthly multi-asset ETF allocator that selects the top half of assets with positive 6-month momentum (skipping the last 5 days) and weights survivors by inverse volatility. | [files/](items/low-vol-momentum-blend/files) |
| [Trend-Filtered Inverse-Volatility Risk Parity](items/trend-filtered-risk-parity/README.en.md) | US | Monthly inverse-volatility allocation across SPY, QQQ, TLT, and GLD that automatically routes any risk asset trading below its 200-day moving average into SHY cash equivalents. | [files/](items/trend-filtered-risk-parity/files) |

### Market Screeners (3)

| Work | Domains | Summary | Source |
| --- | --- | --- | --- |
| [High ROE Quality Value](items/high-roe-quality-value/README.en.md) ★ | US | Screen US equities with positive P/E (TTM) up to 18x and ROE (TTM) at or above 15%, grouped by industry. | [files/](items/high-roe-quality-value/files) |
| [Minervini Trend Template](items/minervini-trend-template/README.en.md) ★ | US, CN A-Shares | Classic Stage-2 uptrend formula: bullish 50/150/200 SMA alignment, rising 200D SMA, within 25% of 52W high, and top-30% 6M relative strength. | [files/](items/minervini-trend-template/files) |
| [A-Share VCP Low-Volume Pullback](items/ashare-vcp-pullback-script/README.en.md) ★ | CN A-Shares | Python script screening A-shares in a medium-term uptrend with 10-day volatility contraction vs. prior 30 days and a 3-day low-volume pullback near SMA20. | [files/](items/ashare-vcp-pullback-script/files) |

<sub>★ = Featured pick in TALYX Discover.</sub>

---

## Supported Categories

| Module | Category | Scope | Preview | Description |
| --- | --- | --- | --- | --- |
| `chart` | `indicator` | Global (`My indicators`) | 16:9 Dark & Light WebP | Custom Pine-style Python chart indicators |
| `quant` | `strategy` | Workspace | 16:9 Dark & Light WebP | Event-driven `Strategy` backtests |
| `quant` | `signal` | Workspace | 16:9 Dark & Light WebP | Cross-sectional & time-series alpha factors |
| `quant` | `allocation` | Workspace | 16:9 Dark & Light WebP | Portfolio weighting & risk allocation models |
| `market` | `screener` | Workspace | `ruleSnippet` card | Condition, formula, or Python script screeners |

Looking to publish a **full third-party TALYX module** (with its own backend process, workspace panels, or data source)? Host it in your own public repository with a GitHub Release and submit a [Third-Party Module Lead](https://github.com/TalyxTerminal/tt-community/issues/new?template=third-party-module.yml).

---

## How Catalog Delivery Works

The published catalog index lives on the dedicated **`catalog`** branch at [`index.json`](https://raw.githubusercontent.com/TalyxTerminal/tt-community/catalog/index.json) and is updated automatically by GitHub Actions whenever `main` changes:

- Every entry pins `itemCommit` to the exact `main` commit that last modified `items/<id>/`.
- Every `item.json`, `README.*.md`, preview image, and source file under `files/` carries a verified SHA-256 digest and byte size.
- TALYX verifies all hashes before writing imported files and never executes imported code until you explicitly open and run it.

```text
tt-community/
├── items/<item-id>/
│   ├── meta.json            # Author metadata & structured payload
│   ├── item.json            # Generated canonical manifest (sha256 + size)
│   ├── README.en.md         # Safe Markdown documentation (English)
│   ├── README.zh-CN.md      # Safe Markdown documentation (Simplified Chinese)
│   ├── preview.webp         # 16:9 dark preview (visual categories)
│   ├── preview-light.webp   # 16:9 light preview (visual categories)
│   └── files/               # Plain-text UTF-8 source code
├── scripts/
│   ├── build_catalog.py     # Pure stdlib validator & catalog builder
│   └── serve_local.py       # Local loopback feed server for testing
└── .github/
    ├── ISSUE_TEMPLATE/third-party-module.yml
    ├── PULL_REQUEST_TEMPLATE.md
    └── workflows/catalog.yml
```

---

## Submitting a Work

1. Fork this repository and create `items/<item-id>/` following [CONTRIBUTING.md](CONTRIBUTING.md).
2. Generate `item.json` and run full local validation (Python 3.11+ stdlib only):
   ```bash
   python scripts/build_catalog.py --write-items-only
   python scripts/build_catalog.py --check --require-previews
   ```
3. Preview and test one-click import inside your local TALYX instance:
   ```bash
   python scripts/build_catalog.py --item-commit 0000000000000000000000000000000000000000
   python scripts/serve_local.py
   # Start TALYX with TALYX_COMMUNITY_FEED=http://127.0.0.1:18987
   ```
4. Open a Pull Request against `main`. Automated CI verifies schema, Python AST syntax, Safe Markdown, bitmap headers, zero private references, and file checksums.

---

## Security & Open-Source Boundaries

- **Auditable plain text only**: All source files must be UTF-8 text (≤ 512 KB combined per item); binaries and obfuscated blobs are rejected.
- **Zero execution on import**: TALYX only runs AST syntax checks during import; nothing executes automatically.
- **Zero private references**: No personal watchlists, local disk paths, private broker prefixes (`mt5:`, `import:`, `local:`), or private Quant snapshot references (`$lib.*`, `versionId`, `freezeId`).
- **Safe Markdown & bitmap-only previews**: Item READMEs forbid raw HTML, embedded images, and non-`https://` links; previews must be valid PNG/JPEG/WebP bitmaps (SVG rejected).
- **Open-source license required**: Every work declares an OSI-recognized SPDX license in `meta.json`.

---

## Community & License

- **Main Repository**: [TalyxTerminal/TalyxTerminal](https://github.com/TalyxTerminal/TalyxTerminal)
- **Discussions**: [GitHub Discussions](https://github.com/TalyxTerminal/TalyxTerminal/discussions)
- **Discord**: <https://discord.gg/7GZ87RJ8CU>

Repository tooling, templates, and documentation are licensed under the [MIT License](LICENSE). Individual community works under `items/<id>/` are licensed under the SPDX license declared in each item's `meta.json`.
