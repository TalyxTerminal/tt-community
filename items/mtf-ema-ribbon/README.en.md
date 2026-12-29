# Multi-Timeframe EMA Ribbon

Projects a higher-timeframe three-EMA trend ribbon (`9 / 21 / 34` by default) directly onto your execution chart with strict non-repainting bar alignment (`barmerge.lookahead_off`).

## Auto Higher-Timeframe Mapping

When `htf` is left blank (default), the indicator automatically selects one timeframe tier above the active chart:

- `< 15m` chart -> `1H` (`60`)
- `15m – 1H` chart -> `4H` (`240`)
- `4H` chart -> `1D` (`D`)
- `1D` chart -> `1W` (`W`)
- `1W+` chart -> `1M` (`M`)

If an explicit `htf` is chosen that is lower than the current chart timeframe, it safely falls back to the chart timeframe.

## Usage Tips

- When both the inner (`Fast–Mid`) and outer (`Mid–Slow`) clouds align in green, higher-timeframe trend structure is firmly bullish; red alignment confirms bearish structure.
- Use lower-timeframe pullbacks into the higher-timeframe EMA cloud to frame trend-aligned entries.
