# WaveTrend Oscillator

A smooth momentum and cycle oscillator normalized by exponential mean absolute deviation of the typical price (`hlc3`).

## Components

- **WT1 (Fast Wave)**: Exponential moving average of the normalized price channel index.
- **WT2 (Signal Line)**: Simple moving average of WT1, with directional fill between WT1 and WT2.
- **Momentum Histogram**: `WT1 - WT2` columns highlighting acceleration and deceleration.
- **Overbought / Oversold Zones**: Shaded bands at `+53 / +60` and `-53 / -60`.
- **Crossover Dots**: Green dots mark bullish crossovers (`WT1` crossing above `WT2`); red dots mark bearish crossunders.

## Usage Tips

- Crossovers occurring inside or emerging from the oversold (`-53` to `-60`) and overbought (`+53` to `+60`) bands typically carry higher mean-reversion signal quality than mid-range crosses.
- Pair with a higher-timeframe trend filter to avoid fading strong directional trends.
