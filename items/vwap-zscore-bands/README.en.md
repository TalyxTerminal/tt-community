# VWAP Z-Score Bands

Plots a session-anchored Volume Weighted Average Price (`VWAP`) surrounded by three tiered volume-weighted standard deviation envelopes (`+/-1`, `+/-2`, and `+/-3` sigma) with soft shaded zones and an exact `VWAP Z-Score` readout in the data window.

## Adaptive Anchor Mode

In `Auto` mode (default), the VWAP anchor adjusts cleanly to the chart timeframe so the bands remain meaningful everywhere:

- Intraday charts (`< 1D`) anchor to each new day (`D`).
- Daily charts (`1D`) anchor to each new week (`W`).
- Weekly and higher charts anchor to each new month (`M`).

## Usage Tips

- **Balanced / Range Sessions**: Price oscillating between `-1` and `+1` sigma reflects fair-value rotation; moves toward `+/-2` to `+/-3` sigma often indicate overextension.
- **Trend Days**: Persistent acceptance outside `+1` sigma (or below `-1` sigma) signals directional imbalance rather than mean reversion.
