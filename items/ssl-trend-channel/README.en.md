# SSL Trend Channel

A classic Semaphore Signal Level (SSL) trend baseline constructed from moving averages of bar `high` and bar `low`.

## How It Works

1. Computes matching `SMA` (or `EMA`) channels over `high` and `low` for `length` bars.
2. Maintains directional state: switches bullish (`+1`) when `close` finishes above the high average, bearish (`-1`) when `close` finishes below the low average, and holds prior state inside the channel.
3. Swaps `SSL Up` and `SSL Down` on regime flips, creating a crisp crossover with green fill in uptrends and red fill in downtrends.

## Usage Tips

- Pullbacks into the channel interior while the regime remains unchanged often act as dynamic continuation zones.
- Switch `ma_type` to `EMA` for slightly faster responsiveness on high-volatility markets.
