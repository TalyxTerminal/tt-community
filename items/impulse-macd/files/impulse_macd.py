"""@pyne"""
from pynecore.lib import (
    alertcondition,
    color,
    high,
    hlc3,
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
    "Zero-zone filtered MACD using smoothed high/low deadband channels and a "
    "zero-lag double-EMA source to suppress sideways noise."
)
CATEGORY = "Oscillators"


@script.indicator("Impulse MACD", shorttitle="Imp MACD", overlay=False)
def main(
    ma_length: int = input.int(34, "MA Length", minval=2),
    signal_length: int = input.int(9, "Signal Length", minval=1),
    bull_strong: color.Color = input.color(color.rgb(16, 185, 129), "Bullish Impulse", group="Colors"),
    bull_weak: color.Color = input.color(color.rgb(16, 185, 129, 45), "Bullish Cooling", group="Colors"),
    bear_strong: color.Color = input.color(color.rgb(239, 68, 68), "Bearish Impulse", group="Colors"),
    bear_weak: color.Color = input.color(color.rgb(239, 68, 68, 45), "Bearish Cooling", group="Colors"),
    neutral_col: color.Color = input.color(color.rgb(120, 128, 142), "Flat Zone", group="Colors"),
    signal_col: color.Color = input.color(color.rgb(245, 158, 11), "Signal Line", group="Colors"),
    hist_bull: color.Color = input.color(color.rgb(59, 130, 246, 55), "Histogram Positive", group="Colors"),
    hist_bear: color.Color = input.color(color.rgb(245, 158, 11, 55), "Histogram Negative", group="Colors"),
):
    src = hlc3
    hi_smma = ta.rma(high, ma_length)
    lo_smma = ta.rma(low, ma_length)

    # Zero-lag double EMA of typical price
    ema1 = ta.ema(src, ma_length)
    ema2 = ta.ema(ema1, ma_length)
    mi = ema1 + (ema1 - ema2)

    if na(mi) or na(hi_smma) or na(lo_smma):
        md_val = na(float)
    elif mi > hi_smma:
        md_val = mi - hi_smma
    elif mi < lo_smma:
        md_val = mi - lo_smma
    else:
        md_val = 0.0

    md: Series[float] = md_val
    sb = ta.sma(md, signal_length)
    sh = md - sb

    prev_md = nz(md[1], 0.0)
    if na(md) or md == 0.0:
        md_color = neutral_col
    elif md > 0.0:
        md_color = bull_strong if md >= prev_md else bull_weak
    else:
        md_color = bear_strong if md <= prev_md else bear_weak

    sh_color = hist_bull if (not na(sh) and sh >= 0.0) else hist_bear

    hline(0.0, "Zero Line", color=color.new(color.rgb(120, 128, 142), 50), linestyle=hline.style_dashed)
    plot(sh, "Histogram", color=sh_color, style=plot.style_columns)
    plot(md, "Impulse", color=md_color, linewidth=2)
    plot(sb, "Signal", color=signal_col, linewidth=2)

    bull_exit = not na(md) and md > 0.0 and prev_md <= 0.0
    bear_exit = not na(md) and md < 0.0 and prev_md >= 0.0
    alertcondition(bull_exit, title="Bullish Impulse Breakout")
    alertcondition(bear_exit, title="Bearish Impulse Breakout")
