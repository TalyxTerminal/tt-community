"""@pyne"""
from pynecore.lib import (
    alertcondition,
    barmerge,
    close,
    color,
    fill,
    input,
    na,
    plot,
    request,
    script,
    syminfo,
    ta,
    timeframe,
)
from pynecore.types import Series

DESCRIPTION = (
    "Higher-timeframe fast, medium, and slow EMA trend ribbon overlaid on the "
    "current chart via non-repainting request.security."
)
CATEGORY = "Moving Averages"


@script.indicator("Multi-Timeframe EMA Ribbon", shorttitle="MTF EMA", overlay=True)
def main(
    htf: str = input.timeframe("", "Higher Timeframe (blank = Auto)"),
    fast_length: int = input.int(9, "Fast EMA Length", minval=2),
    mid_length: int = input.int(21, "Medium EMA Length", minval=2),
    slow_length: int = input.int(34, "Slow EMA Length", minval=2),
    bull_color: color.Color = input.color(color.rgb(16, 185, 129), "Bullish Ribbon", group="Colors"),
    bear_color: color.Color = input.color(color.rgb(239, 68, 68), "Bearish Ribbon", group="Colors"),
    mid_line_color: color.Color = input.color(color.rgb(59, 130, 246), "Medium EMA Color", group="Colors"),
):
    cur_sec = timeframe.in_seconds()
    if htf == "":
        if cur_sec < 900:
            target_tf = "60"
        elif cur_sec < 14400:
            target_tf = "240"
        elif cur_sec < 86400:
            target_tf = "D"
        elif cur_sec < 604800:
            target_tf = "W"
        else:
            target_tf = "M"
    else:
        req_sec = timeframe.in_seconds(htf)
        target_tf = timeframe.period if req_sec < cur_sec else htf

    htf_fast_raw, htf_mid_raw, htf_slow_raw = request.security(
        syminfo.tickerid,
        target_tf,
        (ta.ema(close, fast_length), ta.ema(close, mid_length), ta.ema(close, slow_length)),
        barmerge.gaps_off,
        barmerge.lookahead_off,
    )

    ema_fast: Series[float] = htf_fast_raw
    ema_mid: Series[float] = htf_mid_raw
    ema_slow: Series[float] = htf_slow_raw

    is_bull_inner = not na(ema_fast) and not na(ema_mid) and ema_fast >= ema_mid
    is_bull_outer = not na(ema_mid) and not na(ema_slow) and ema_mid >= ema_slow

    p_fast = plot(ema_fast, "HTF Fast EMA", color=bull_color if is_bull_inner else bear_color, linewidth=2)
    p_mid = plot(ema_mid, "HTF Mid EMA", color=mid_line_color, linewidth=1)
    p_slow = plot(ema_slow, "HTF Slow EMA", color=bull_color if is_bull_outer else bear_color, linewidth=2)

    fill(
        p_fast,
        p_mid,
        color=color.new(bull_color, 80) if is_bull_inner else color.new(bear_color, 80),
        title="Fast-Mid Cloud",
    )
    fill(
        p_mid,
        p_slow,
        color=color.new(bull_color, 88) if is_bull_outer else color.new(bear_color, 88),
        title="Mid-Slow Cloud",
    )

    alertcondition(ta.crossover(ema_fast, ema_slow), title="MTF EMA Bullish Cross")
    alertcondition(ta.crossunder(ema_fast, ema_slow), title="MTF EMA Bearish Cross")
