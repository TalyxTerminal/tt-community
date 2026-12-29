# Dynamic Pivot S/R Zones

Automatically identifies confirmed swing highs and swing lows, clusters nearby levels using an ATR-normalized band width, and draws the highest-priority horizontal support and resistance zones.

## Features

- **Touch-Weighted Clustering**: Multiple pivots landing within `zone_width_atr * ATR(14)` merge into a single stronger zone with deeper fill opacity and a touch count badge such as `R (3)` or `S (2)`.
- **Dynamic Polarity Flip**: Zones above the latest close display as Resistance (red), zones below display as Support (green), and zones straddling price highlight in amber (`S/R`).
- **Clean Layout**: Only the top `max_zones` clusters ranked by touch frequency and proximity to current price are rendered, keeping the price chart uncluttered.

## Usage Tips

- Hover any right-edge badge (`R (3)`, `S (2)`) to view the exact upper and lower price bounds of the zone.
- Increase `left_bars` and `right_bars` (e.g. `12`) to emphasize major macro levels on higher timeframes.
