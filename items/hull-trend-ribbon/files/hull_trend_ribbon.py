"""@pyne"""
import builtins

from pynecore.lib import (
    alertcondition,
    close,
    color,
    fill,
    input,
    na,
    plot,
    script,
    ta,
)
from pynecore.types import Series

DESCRIPTION = (
    "Dual Hull Moving Average (HMA and lagged HMA) forming a responsive, "
    "color-filled bullish/bearish trend cloud."
)
CATEGORY = "Trend"


@script.indicator("Hull Trend Ribbon", shorttitle="Hull Ribbon", overlay=True)
def main(
    src: float = input.source(close, "Source"),
    length: int = input.int(55, "Hull Length", minval=2),
    lag_bars: int = input.int(2, "Ribbon Lag Bars", minval=1, maxval=20),
    show_flips: bool = input.bool(True, "Show Trend Flip Dots"),
    bull_color: color.Color = input.color(color.rgb(16, 185, 129), "Bullish Color", group="Colors"),
    bear_color: color.Color = input.color(color.rgb(239, 68, 68), "Bearish Color", group="Colors"),
):
    mhull: Series[float] = ta.hma(src, length)
    shull: Series[float] = mhull[builtins.int(lag_bars)]

    is_bull = not na(mhull) and not na(shull) and mhull >= shull
    line_col = bull_color if is_bull else bear_color
    cloud_col = color.new(bull_color, 78) if is_bull else color.new(bear_color, 78)

    p_fast = plot(mhull, "Hull Fast", color=line_col, linewidth=2)
    p_slow = plot(shull, "Hull Slow", color=color.new(line_col, 35), linewidth=1)
    fill(p_fast, p_slow, color=cloud_col, title="Hull Cloud")

    bull_flip = ta.crossover(mhull, shull)
    bear_flip = ta.crossunder(mhull, shull)
    flip_val = shull if (show_flips and (bull_flip or bear_flip)) else na(float)
    flip_col = bull_color if bull_flip else bear_color
    plot(flip_val, "Trend Flip", color=flip_col, style=plot.style_circles, linewidth=4)

    alertcondition(bull_flip, title="Hull Trend Bullish Flip")
    alertcondition(bear_flip, title="Hull Trend Bearish Flip")
