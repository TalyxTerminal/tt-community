# Hull Trend Ribbon

Constructs a low-lag trend cloud from a Hull Moving Average (`HMA`) paired with its lagged counterpart (`HMA[lag_bars]`).

## How It Works

- **Fast Edge**: `ta.hma(src, length)` reacts rapidly to directional acceleration while remaining significantly smoother than an equivalent EMA.
- **Slow Edge**: `HMA` lagged by `lag_bars` (default `2`) turns slope changes directly into ribbon width and clean crossovers.
- **Color Regime**: Green cloud when `HMA >= HMA[lag_bars]` (rising slope), red cloud when `HMA < HMA[lag_bars]` (falling slope), with optional circle markers at trend flips.

## Usage Tips

- Ribbon width visually conveys trend velocity: widening bands indicate accelerating momentum, while narrowing ribbons warn of exhaustion or consolidation.
- Use `length = 55` for swing trend filtering or shorten to `21–34` for faster intraday entries.
