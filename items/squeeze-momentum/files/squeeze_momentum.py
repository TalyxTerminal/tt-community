"""@pyne"""
from pynecore.lib import (
    alertcondition,
    close,
    color,
    high,
    hline,
    input,
    low,
    na,
    nz,
    plot,
    script,
    ta,
)
from pynecore.types import Series

DESCRIPTION = (
    "Volatility compression and linear-regression momentum oscillator comparing "
    "Bollinger Bands against Keltner Channels."
)
CATEGORY = "Momentum"


@script.indicator("Squeeze Momentum", shorttitle="SQZ Mom", overlay=False)
def main(
    bb_length: int = input.int(20, "BB Length", minval=2),
    bb_mult: float = input.float(2.0, "BB Multiplier", minval=0.1, step=0.1),
    kc_length: int = input.int(20, "KC Length", minval=2),
    kc_mult: float = input.float(1.5, "KC Multiplier", minval=0.1, step=0.1),
    use_true_range: bool = input.bool(True, "Use True Range for KC"),
    bull_grow: color.Color = input.color(color.rgb(16, 185, 129), "Positive Rising", group="Colors"),
    bull_fall: color.Color = input.color(color.rgb(16, 185, 129, 55), "Positive Falling", group="Colors"),
    bear_fall: color.Color = input.color(color.rgb(239, 68, 68), "Negative Falling", group="Colors"),
    bear_grow: color.Color = input.color(color.rgb(239, 68, 68, 55), "Negative Rising", group="Colors"),
    sqz_on_col: color.Color = input.color(color.rgb(245, 158, 11), "Squeeze On", group="Colors"),
    sqz_off_col: color.Color = input.color(color.rgb(59, 130, 246), "Squeeze Release", group="Colors"),
    sqz_none_col: color.Color = input.color(color.rgb(120, 128, 142), "Neutral", group="Colors"),
):
    # Bollinger Bands
    bb_basis = ta.sma(close, bb_length)
    bb_dev = bb_mult * ta.stdev(close, bb_length)
    bb_upper = bb_basis + bb_dev
    bb_lower = bb_basis - bb_dev

    # Keltner Channels
    kc_basis = ta.sma(close, kc_length)
    tr_series = ta.tr(True)
    bar_span = tr_series if use_true_range else (high - low)
    kc_range = ta.sma(bar_span, kc_length)
    kc_upper = kc_basis + kc_range * kc_mult
    kc_lower = kc_basis - kc_range * kc_mult

    # Squeeze state
    sqz_on: Series[bool] = (bb_lower > kc_lower) and (bb_upper < kc_upper)
    sqz_off = (bb_lower < kc_lower) and (bb_upper > kc_upper)
    sqz_color = sqz_on_col if sqz_on else (sqz_off_col if sqz_off else sqz_none_col)

    # Linear regression momentum around midpoint of Donchian midline and SMA
    highest_h = ta.highest(high, kc_length)
    lowest_l = ta.lowest(low, kc_length)
    mid_avg = ((highest_h + lowest_l) / 2.0 + kc_basis) / 2.0
    mom: Series[float] = ta.linreg(close - mid_avg, kc_length, 0)

    prev_mom = nz(mom[1], 0.0)
    if na(mom):
        hist_color = sqz_none_col
    elif mom > 0:
        hist_color = bull_grow if mom > prev_mom else bull_fall
    else:
        hist_color = bear_fall if mom < prev_mom else bear_grow

    hline(0.0, "Zero Line", color=color.new(color.rgb(120, 128, 142), 55), linestyle=hline.style_dashed)
    plot(mom, "Momentum", color=hist_color, style=plot.style_columns)
    plot(0.0, "Squeeze State", color=sqz_color, style=plot.style_circles, linewidth=3)

    released = sqz_off and bool(sqz_on[1])
    alertcondition(released and not na(mom) and mom > 0, title="Bullish Squeeze Release")
    alertcondition(released and not na(mom) and mom < 0, title="Bearish Squeeze Release")
