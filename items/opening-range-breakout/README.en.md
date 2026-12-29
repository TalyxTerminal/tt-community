# Opening Range Breakout

Captures the high/low boundaries of the first `or_bars` bars of each trading session, shades the opening range, projects symmetrical `1x` and `2x` range-width targets, and marks the first directional closing breakout.

## Works on Both Intraday and Daily Charts

- **Intraday (`5m`, `15m`, `1H`, etc.)**: `Auto` mode anchors to each daily session (`D`), locking the opening high/low over the first `or_bars` candles (e.g. `or_bars = 2` equals a 30-minute range on a 15m chart).
- **Daily (`1D`)**: `Auto` mode anchors to each weekly session (`W`), framing the opening days of the week and projecting weekly `1x` / `2x` targets without leaving blank lines.
- **Clean Session Breaks**: Uses broken-line plots so levels reset cleanly at each new session without diagonal connector artifacts.

## Usage Tips

- Watch for a decisive close outside `OR High` or `OR Low` followed by a shallow retest of the broken boundary toward `Target +1x` / `Target -1x`.
- Adjust `or_bars` to match your preferred opening window (for example, `3` bars on a `5m` chart for a 15-minute opening range).
