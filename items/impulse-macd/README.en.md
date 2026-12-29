# Impulse MACD

A noise-filtered momentum oscillator that flattens to zero during range-bound consolidations and breaks away decisively only when directional impulse exceeds the high/low smoothed average band.

## How It Works

1. Computes smoothed moving averages (`RMA` / `SMMA`) of `high` and `low` over `ma_length` bars to form a neutral volatility channel.
2. Computes a zero-lag double EMA (`2 * EMA - EMA(EMA)`) of the typical price `hlc3`.
3. Outputs the excess above the high channel (positive impulse), the deficit below the low channel (negative impulse), or exactly `0` while inside the channel.
4. Adds an SMA signal line and a difference histogram (`Impulse - Signal`).

## Usage Tips

- Flat gray segments along zero indicate choppy sideways conditions where standard MACD often whipsaws.
- Look for clean exits from the zero flatline followed by expanding histogram columns in the direction of the break.
