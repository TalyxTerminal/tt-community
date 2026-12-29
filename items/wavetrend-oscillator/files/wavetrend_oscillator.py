"""@pyne"""
from pynecore.lib import (
    alertcondition,
    color,
    fill,
    hlc3,
    hline,
    input,
    math,
    na,
    plot,
    script,
    ta,
)
from pynecore.types import Series

DESCRIPTION = (
    "Double-smoothed typical-price oscillator with overbought/oversold zones, "
    "momentum histogram, and signal crossover markers."
)
CATEGORY = "Oscillators"


@script.indicator("WaveTrend Oscillator", shorttitle="WaveTrend", overlay=False)
def main(
    channel_length: int = input.int(10, "Channel Length", minval=1),
    average_length: int = input.int(21, "Average Length", minval=1),
    signal_length: int = input.int(4, "Signal Length", minval=1),
    ob_level_1: float = input.float(60.0, "Overbought 1", group="Levels"),
    ob_level_2: float = input.float(53.0, "Overbought 2", group="Levels"),
    os_level_2: float = input.float(-53.0, "Oversold 2", group="Levels"),
    os_level_1: float = input.float(-60.0, "Oversold 1", group="Levels"),
    wt1_color: color.Color = input.color(color.rgb(16, 185, 129), "WT1 Color", group="Colors"),
    wt2_color: color.Color = input.color(color.rgb(239, 68, 68), "WT2 Color", group="Colors"),
    hist_color: color.Color = input.color(color.rgb(59, 130, 246, 65), "Histogram Color", group="Colors"),
):
    ap = hlc3
    esa = ta.ema(ap, channel_length)
    abs_dev = ta.ema(math.abs(ap - esa), channel_length)
    ci = (ap - esa) / (0.015 * abs_dev) if (not na(abs_dev) and abs_dev > 0.0) else 0.0

    wt1: Series[float] = ta.ema(ci, average_length)
    wt2: Series[float] = ta.sma(wt1, signal_length)
    diff = wt1 - wt2

    h_ob1 = hline(ob_level_1, "Overbought 1", color=color.new(color.rgb(239, 68, 68), 45), linestyle=hline.style_solid)
    h_ob2 = hline(ob_level_2, "Overbought 2", color=color.new(color.rgb(239, 68, 68), 65), linestyle=hline.style_dashed)
    hline(0.0, "Zero Line", color=color.new(color.rgb(120, 128, 142), 55), linestyle=hline.style_dotted)
    h_os2 = hline(os_level_2, "Oversold 2", color=color.new(color.rgb(16, 185, 129), 65), linestyle=hline.style_dashed)
    h_os1 = hline(os_level_1, "Oversold 1", color=color.new(color.rgb(16, 185, 129), 45), linestyle=hline.style_solid)
    fill(h_ob1, h_ob2, color=color.new(color.rgb(239, 68, 68), 88), title="Overbought Zone")
    fill(h_os2, h_os1, color=color.new(color.rgb(16, 185, 129), 88), title="Oversold Zone")

    plot(diff, "Momentum", color=hist_color, style=plot.style_columns)
    p1 = plot(wt1, "WT1", color=wt1_color, linewidth=2)
    p2 = plot(wt2, "WT2", color=wt2_color, linewidth=1)
    fill(p1, p2, color=color.new(wt1_color, 84) if wt1 >= wt2 else color.new(wt2_color, 84), title="Wave Fill")

    bull_cross = ta.crossover(wt1, wt2)
    bear_cross = ta.crossunder(wt1, wt2)
    cross_any = bull_cross or bear_cross
    cross_col = wt1_color if bull_cross else wt2_color
    plot(wt2 if cross_any else na(float), "Cross", color=cross_col, style=plot.style_circles, linewidth=4)

    alertcondition(bull_cross, title="WaveTrend Bullish Cross")
    alertcondition(bear_cross, title="WaveTrend Bearish Cross")
