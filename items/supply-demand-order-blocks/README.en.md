# Supply & Demand Order Blocks

Identifies origin candles that precede strong, ATR-filtered directional breakouts and projects them forward as Demand (bullish) and Supply (bearish) zones with dotted 50% equilibrium lines.

## Zone Lifecycle

1. **Active (`Demand` / `Supply`)**: Created when a strong impulse candle (`body >= impulse_atr * ATR(14)`) closes beyond the recent `swing_length`-bar high or low, anchored to the most recent opposing candle within `candle_lookback` bars.
2. **Retested (`Tested`)**: When price later wicks into the zone without closing through the far edge, the fill softens and the label updates to reflect the test.
3. **Mitigated (`Mitigated`)**: Once a candle closes beyond the far boundary of the zone, extension stops and the zone switches to a faded dashed box (or is removed if `hide_mitigated` is enabled).

## Usage Tips

- Fresh, untested zones aligned with the prevailing trend typically produce cleaner reactions than repeatedly tested blocks.
- Switch `body_only` on for tighter zone bounds on instruments with long news wicks.
