"""@pyne"""
from pynecore.lib import (
    alertcondition,
    bar_index,
    close,
    color,
    display,
    fill,
    high,
    hl2,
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
    ta,
)
from pynecore.types import Persistent

DESCRIPTION = (
    "Volatility-adjusted trailing stop anchored to rolling highest/lowest price "
    "minus/plus a multiple of ATR with directional flip signals."
)
CATEGORY = "Volatility"


@script.indicator("Chandelier ATR Exit", shorttitle="Chandelier", overlay=True)
def main(
    length: int = input.int(22, "Lookback Period", minval=2),
    atr_length: int = input.int(22, "ATR Period", minval=2),
    mult: float = input.float(3.0, "ATR Multiplier", minval=0.5, step=0.1),
    use_close: bool = input.bool(True, "Use Close for Extremes"),
    show_labels: bool = input.bool(True, "Show Buy/Sell Flip Labels"),
    bull_color: color.Color = input.color(color.rgb(16, 185, 129), "Long Stop Color", group="Colors"),
    bear_color: color.Color = input.color(color.rgb(239, 68, 68), "Short Stop Color", group="Colors"),
):
    hi_src = close if use_close else high
    lo_src = close if use_close else low
    highest_val = ta.highest(hi_src, length)
    lowest_val = ta.lowest(lo_src, length)
    atr_off = ta.atr(atr_length) * mult

    long_stop: Persistent[float] = na(float)
    short_stop: Persistent[float] = na(float)
    dir_state: Persistent[int] = 1

    prev_long = long_stop
    prev_short = short_stop
    prev_dir = dir_state

    if not na(highest_val) and not na(lowest_val) and not na(atr_off):
        raw_long = highest_val - atr_off
        raw_short = lowest_val + atr_off
        prev_c = close[1] if bar_index > 0 else close

        if not na(prev_long) and prev_c > prev_long:
            long_stop = math.max(raw_long, prev_long)
        else:
            long_stop = raw_long

        if not na(prev_short) and prev_c < prev_short:
            short_stop = math.min(raw_short, prev_short)
        else:
            short_stop = raw_short

        if not na(prev_short) and close > prev_short:
            dir_state = 1
        elif not na(prev_long) and close < prev_long:
            dir_state = -1

    is_long = dir_state == 1
    active_stop = long_stop if is_long else short_stop
    plot(active_stop, "Active Stop", display=display.data_window)

    p_long = plot(long_stop if is_long else na(float), "Long Stop", color=bull_color, linewidth=2, style=plot.style_linebr)
    p_short = plot(short_stop if not is_long else na(float), "Short Stop", color=bear_color, linewidth=2, style=plot.style_linebr)
    p_mid = plot(hl2, "Price Mid", display=display.none)

    fill(p_mid, p_long, color=color.new(bull_color, 90), title="Long Trailing Zone")
    fill(p_mid, p_short, color=color.new(bear_color, 90), title="Short Trailing Zone")

    buy_flip = dir_state == 1 and prev_dir == -1 and not na(long_stop)
    sell_flip = dir_state == -1 and prev_dir == 1 and not na(short_stop)

    plotshape(
        buy_flip and show_labels,
        title="Buy Flip",
        style=shape.labelup,
        location=location.belowbar,
        color=bull_color,
        textcolor=color.white,
        text="Buy",
        size=size.tiny,
    )
    plotshape(
        sell_flip and show_labels,
        title="Sell Flip",
        style=shape.labeldown,
        location=location.abovebar,
        color=bear_color,
        textcolor=color.white,
        text="Sell",
        size=size.tiny,
    )

    alertcondition(buy_flip, title="Chandelier Bullish Flip")
    alertcondition(sell_flip, title="Chandelier Bearish Flip")
