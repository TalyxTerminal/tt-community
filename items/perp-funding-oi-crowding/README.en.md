# Perpetual Funding & Open Interest Crowding Reversal

A crypto-perpetual cross-sectional factor built on TALYX's causal derivative fields (`$funding_rate` and `$open_interest`) to identify leveraged crowding extremes and capture both carry and positioning mean-reversion.

## Factor Formula

```text
-0.5 * CSRank(Mean($funding_rate, 3)) - 0.5 * CSRank(Sign($funding_rate) * ($open_interest / Ref($open_interest, 5) - 1))
```

1. **Funding Carry / Crowding Leg (`-0.5 * CSRank(Mean($funding_rate, 3))`)**: Penalizes perpetuals with persistently elevated positive funding (expensive, crowded longs) and favors negative or low funding contracts that earn positive carry on the long side.
2. **Directional OI Build-Up Leg (`-0.5 * CSRank(Sign($funding_rate) * ($open_interest / Ref($open_interest, 5) - 1))`)**:
   - Positive funding combined with surging 5-day open interest signals aggressive leveraged long build-up -> receives a low score (short leg).
   - Negative funding combined with surging 5-day open interest signals aggressive leveraged short build-up -> receives a high score (long / short-squeeze leg).

## Applicable Markets & Data

- Designed specifically for USDT-margined linear perpetual contracts (`CRYPTO_PERP`).
- Defaults to 8 liquid Binance perpetual contracts (`BTC`, `ETH`, `BNB`, `SOL`, `XRP`, `DOGE`, `ADA`, `AVAX`) using free Binance daily bars, funding rates, and open interest history (`2026-07-01` to latest, `groups: 4`), with `includeFunding: true` so real funding carry is accounted for inside backtest returns.

## Costs & Limitations

- **API history depth for OI**: Exchange public open-interest endpoints can have shorter history than price klines on some venues; Quant automatically aligns valid observations causally (`knownAt <= closeAt`).
- **Short-horizon turnover**: 3-day holding turnover is higher than equity fundamental factors; always inspect net-of-cost long-short returns and `fundingCost` attribution rather than gross IC alone.
- **Altcoin tail squeezes**: Shorting low-liquidity altcoins purely on high funding can suffer violent squeezes during speculative mania; restrict the universe to major high-liquidity contracts or pair with volatility caps.
