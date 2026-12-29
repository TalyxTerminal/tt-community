# Squeeze Momentum

Detects low-volatility consolidation regimes where Bollinger Bands contract inside Keltner Channels, paired with a four-state linear-regression momentum histogram.

## How It Works

- **Volatility Compression (Squeeze On)**: When both Bollinger Band boundaries sit inside the Keltner Channel, amber dots appear along the zero line, signaling coiled price energy.
- **Volatility Expansion (Squeeze Release)**: When Bollinger Bands expand back outside the Keltner Channel, blue dots mark the release.
- **Directional Momentum**: Linear regression of `close` relative to the average of the Donchian midpoint and SMA produces a smooth oscillator:
  - Bright green: positive and rising momentum
  - Muted green: positive but fading momentum
  - Bright red: negative and accelerating downward momentum
  - Muted red: negative but recovering momentum

## Usage Tips

- Watch for several consecutive amber squeeze dots followed by the first blue release dot accompanied by rising histogram bars.
- Works across equities, crypto, and FX on intraday (15m, 1H, 4H) and daily charts.
- Built-in alert conditions trigger on bullish and bearish squeeze releases.
