"""@pyne"""
from enum import StrEnum

from pynecore.lib import (
    alertcondition,
    bar_index,
    close,
    color,
    display,
    fill,
    high,
    input,
    location,
    low,
    math,
    na,
    plot,
    plotshape,
    script,
    shape,
    size,
    timeframe,
)
from pynecore.types import Persistent

DESCRIPTION = (
    "Opening Range Breakout (ORB) plotting the initial session high/low range, "
    "midpoint, 1x and 2x range extension targets, and first breakout signals."
)
CATEGORY = "Price Action"


class SessionAnchor(StrEnum):
    AUTO = "Auto"
    DAILY = "D"
    WEEKLY = "W"
    MONTHLY = "M"


@script.indicator("Opening Range Breakout", shorttitle="ORB", overlay=True)
def main(
    anchor: SessionAnchor = input.enum(SessionAnchor.AUTO, "Session Anchor"),
    or_bars: int = input.int(2, "Opening Range Bars", minval=1, maxval=24),
    show_ext_1x: bool = input.bool(True, "Show +/-1x Extension Targets", group="Targets"),
    show_ext_2x: bool = input.bool(True, "Show +/-2x Extension Targets", group="Targets"),
    show_breakouts: bool = input.bool(True, "Show Breakout Markers", group="Targets"),
    high_color: color.Color = input.color(color.rgb(16, 185, 129), "OR High / Bullish", group="Colors"),
    low_color: color.Color = input.color(color.rgb(239, 68, 68), "OR Low / Bearish", group="Colors"),
    mid_color: color.Color = input.color(color.rgb(120, 128, 142), "OR Midline", group="Colors"),
    ext_color: color.Color = input.color(color.rgb(59, 130, 246), "Extension Targets", group="Colors"),
):
    chg_d = timeframe.change("D")
    chg_w = timeframe.change("W")
    chg_m = timeframe.change("M")

    cur_sec = timeframe.in_seconds()
    if anchor == SessionAnchor.AUTO:
        if cur_sec < 86400:
            new_sess = chg_d
        elif cur_sec < 604800:
            new_sess = chg_w
        else:
            new_sess = chg_m
    elif anchor == SessionAnchor.DAILY:
        new_sess = chg_d
    elif anchor == SessionAnchor.WEEKLY:
        new_sess = chg_w
    else:
        new_sess = chg_m

    sess_bar_count: Persistent[int] = 0
    or_high: Persistent[float] = na(float)
    or_low: Persistent[float] = na(float)
    or_locked: Persistent[bool] = False
    broke_up: Persistent[bool] = False
    broke_down: Persistent[bool] = False

    is_reset = bool(new_sess) or bar_index == 0
    if is_reset:
        sess_bar_count = 1
        or_high = high
        or_low = low
        or_locked = or_bars <= 1
        broke_up = False
        broke_down = False
    else:
        sess_bar_count = sess_bar_count + 1
        if not or_locked:
            or_high = math.max(or_high, high) if not na(or_high) else high
            or_low = math.min(or_low, low) if not na(or_low) else low
            if sess_bar_count >= or_bars:
                or_locked = True

    show_line = not is_reset and not na(or_high) and not na(or_low)
    or_mid = (or_high + or_low) / 2.0 if show_line else na(float)
    or_span = (or_high - or_low) if show_line else na(float)

    p_hi = plot(or_high if show_line else na(float), "OR High", color=high_color, linewidth=2, style=plot.style_linebr)
    plot(or_mid, "OR Mid", color=color.new(mid_color, 35), linewidth=1, style=plot.style_linebr)
    p_lo = plot(or_low if show_line else na(float), "OR Low", color=low_color, linewidth=2, style=plot.style_linebr)
    fill(p_hi, p_lo, color=color.new(ext_color, 90), title="Opening Range Fill")

    ext_ready = show_line and or_locked and not na(or_span) and or_span > 0.0
    d1 = display.all if show_ext_1x else display.none
    plot(or_high + or_span if ext_ready else na(float), "Target +1x", color=color.new(high_color, 30), linewidth=1, style=plot.style_linebr, display=d1)
    plot(or_low - or_span if ext_ready else na(float), "Target -1x", color=color.new(low_color, 30), linewidth=1, style=plot.style_linebr, display=d1)

    d2 = display.all if show_ext_2x else display.none
    plot(or_high + or_span * 2.0 if ext_ready else na(float), "Target +2x", color=color.new(ext_color, 35), linewidth=1, style=plot.style_linebr, display=d2)
    plot(or_low - or_span * 2.0 if ext_ready else na(float), "Target -2x", color=color.new(ext_color, 35), linewidth=1, style=plot.style_linebr, display=d2)

    bo_up = ext_ready and not broke_up and close > or_high
    bo_down = ext_ready and not broke_down and close < or_low
    if bo_up:
        broke_up = True
    if bo_down:
        broke_down = True

    plotshape(
        bo_up and show_breakouts,
        title="ORB Up Breakout",
        style=shape.triangleup,
        location=location.belowbar,
        color=high_color,
        size=size.small,
    )
    plotshape(
        bo_down and show_breakouts,
        title="ORB Down Breakout",
        style=shape.triangledown,
        location=location.abovebar,
        color=low_color,
        size=size.small,
    )

    alertcondition(bo_up, title="Opening Range Bullish Breakout")
    alertcondition(bo_down, title="Opening Range Bearish Breakout")
