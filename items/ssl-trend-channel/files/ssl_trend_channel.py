"""@pyne"""
from enum import StrEnum

from pynecore.lib import (
    alertcondition,
    close,
    color,
    fill,
    high,
    input,
    low,
    na,
    plot,
    script,
    ta,
)
from pynecore.types import Persistent

DESCRIPTION = (
    "Semaphore Signal Level (SSL) trend channel built from moving averages of "
    "bar highs and lows that flip upper/lower roles on directional breakouts."
)
CATEGORY = "Trend"


class MaType(StrEnum):
    SMA = "SMA"
    EMA = "EMA"


@script.indicator("SSL Trend Channel", shorttitle="SSL Channel", overlay=True)
def main(
    length: int = input.int(20, "Channel Length", minval=2),
    ma_type: MaType = input.enum(MaType.SMA, "Moving Average Type"),
    show_flips: bool = input.bool(True, "Show Flip Markers"),
    up_color: color.Color = input.color(color.rgb(16, 185, 129), "SSL Up Color", group="Colors"),
    down_color: color.Color = input.color(color.rgb(239, 68, 68), "SSL Down Color", group="Colors"),
):
    sma_hi = ta.sma(high, length)
    sma_lo = ta.sma(low, length)
    ema_hi = ta.ema(high, length)
    ema_lo = ta.ema(low, length)

    ma_hi = ema_hi if ma_type == MaType.EMA else sma_hi
    ma_lo = ema_lo if ma_type == MaType.EMA else sma_lo

    hlv: Persistent[int] = 0
    prev_hlv = hlv
    if not na(ma_hi) and not na(ma_lo):
        if close > ma_hi:
            hlv = 1
        elif close < ma_lo:
            hlv = -1

    ssl_up = ma_hi if hlv >= 0 else ma_lo
    ssl_down = ma_lo if hlv >= 0 else ma_hi

    p_up = plot(ssl_up, "SSL Up", color=up_color, linewidth=2)
    p_down = plot(ssl_down, "SSL Down", color=down_color, linewidth=2)
    cloud_col = color.new(up_color, 84) if hlv >= 0 else color.new(down_color, 84)
    fill(p_up, p_down, color=cloud_col, title="SSL Fill")

    bull_flip = hlv == 1 and prev_hlv == -1
    bear_flip = hlv == -1 and prev_hlv == 1
    mid_cross = (ssl_up + ssl_down) / 2.0
    flip_val = mid_cross if (show_flips and (bull_flip or bear_flip)) else na(float)
    flip_col = up_color if bull_flip else down_color
    plot(flip_val, "SSL Flip", color=flip_col, style=plot.style_circles, linewidth=4)

    alertcondition(bull_flip, title="SSL Channel Bullish Flip")
    alertcondition(bear_flip, title="SSL Channel Bearish Flip")
