"""@pyne"""
import builtins

from pynecore.lib import (
    alertcondition,
    bar_index,
    close,
    color,
    display,
    fill,
    high,
    hline,
    input,
    label,
    line,
    low,
    na,
    plot,
    script,
    size,
    ta,
)
from pynecore.types import Persistent, Series

DESCRIPTION = (
    "Relative Strength Index with automatic swing-pivot detection for regular "
    "and optional hidden bullish/bearish divergences."
)
CATEGORY = "Oscillators"


@script.indicator(
    "Auto RSI Divergence",
    shorttitle="RSI Div",
    overlay=False,
    behind_chart=False,
    max_lines_count=200,
    max_labels_count=200,
)
def main(
    rsi_length: int = input.int(14, "RSI Length", minval=2),
    pivot_left: int = input.int(5, "Pivot Lookback Left", minval=1, maxval=30),
    pivot_right: int = input.int(3, "Pivot Lookback Right", minval=1, maxval=20),
    min_range: int = input.int(5, "Min Pivot Spacing (Bars)", minval=1, maxval=100),
    max_range: int = input.int(60, "Max Pivot Spacing (Bars)", minval=5, maxval=200),
    show_hidden: bool = input.bool(False, "Show Hidden Divergences"),
    rsi_color: color.Color = input.color(color.rgb(126, 87, 194), "RSI Color", group="Colors"),
    bull_color: color.Color = input.color(color.rgb(16, 185, 129), "Bullish Divergence", group="Colors"),
    bear_color: color.Color = input.color(color.rgb(239, 68, 68), "Bearish Divergence", group="Colors"),
):
    rsi_val: Series[float] = ta.rsi(close, rsi_length)
    ph = ta.pivothigh(rsi_val, pivot_left, pivot_right)
    pl = ta.pivotlow(rsi_val, pivot_left, pivot_right)

    # Keep recent confirmed pivots (bar_idx, rsi_val, price_extreme) to catch multi-swing divergences
    recent_lows: Persistent[list] = []
    recent_highs: Persistent[list] = []
    # Ring buffer of bar highs/lows so dynamic pivot_right lookup never relies on variable Series indexing
    hi_buf: Persistent[list] = []
    lo_buf: Persistent[list] = []

    div_lines: Persistent[list] = []
    div_labels: Persistent[list] = []
    max_keep = 160

    hi_buf.append(high)
    lo_buf.append(low)
    if len(hi_buf) > 64:
        hi_buf.pop(0)
        lo_buf.pop(0)

    pr_int = builtins.int(pivot_right)
    pivot_bar = bar_index - pivot_right
    reg_bull = False
    reg_bear = False
    hid_bull = False
    hid_bear = False

    if not na(pl) and len(lo_buf) > pr_int:
        cur_low = lo_buf[len(lo_buf) - 1 - pr_int]
        # Scan recent pivot lows from newest to oldest within [min_range, max_range]
        for idx in range(len(recent_lows) - 1, -1, -1):
            prev_bar, prev_rsi, prev_px = recent_lows[idx]
            span = pivot_bar - prev_bar
            if span < min_range:
                continue
            if span > max_range:
                break
            if cur_low < prev_px and pl > prev_rsi:
                reg_bull = True
                tip = f"Regular Bullish Divergence\nPrice: {prev_px:.4g} -> {cur_low:.4g}\nRSI: {prev_rsi:.1f} -> {pl:.1f}"
                div_lines.append(
                    line.new(prev_bar, prev_rsi, pivot_bar, pl, color=bull_color, width=2)
                )
                div_labels.append(
                    label.new(
                        pivot_bar,
                        pl,
                        text="Bull",
                        style=label.style_label_up,
                        color=bull_color,
                        textcolor=color.white,
                        size=size.small,
                        tooltip=tip,
                    )
                )
                break
            elif show_hidden and cur_low > prev_px and pl < prev_rsi:
                hid_bull = True
                tip = f"Hidden Bullish Divergence\nPrice: {prev_px:.4g} -> {cur_low:.4g}\nRSI: {prev_rsi:.1f} -> {pl:.1f}"
                div_lines.append(
                    line.new(
                        prev_bar,
                        prev_rsi,
                        pivot_bar,
                        pl,
                        color=color.new(bull_color, 25),
                        width=1,
                        style=line.style_dashed,
                    )
                )
                div_labels.append(
                    label.new(
                        pivot_bar,
                        pl,
                        text="H-Bull",
                        style=label.style_label_up,
                        color=color.new(bull_color, 25),
                        textcolor=color.white,
                        size=size.tiny,
                        tooltip=tip,
                    )
                )
                break
        recent_lows.append((pivot_bar, pl, cur_low))
        if len(recent_lows) > 8:
            recent_lows.pop(0)

    if not na(ph) and len(hi_buf) > pr_int:
        cur_high = hi_buf[len(hi_buf) - 1 - pr_int]
        for idx in range(len(recent_highs) - 1, -1, -1):
            prev_bar, prev_rsi, prev_px = recent_highs[idx]
            span = pivot_bar - prev_bar
            if span < min_range:
                continue
            if span > max_range:
                break
            if cur_high > prev_px and ph < prev_rsi:
                reg_bear = True
                tip = f"Regular Bearish Divergence\nPrice: {prev_px:.4g} -> {cur_high:.4g}\nRSI: {prev_rsi:.1f} -> {ph:.1f}"
                div_lines.append(
                    line.new(prev_bar, prev_rsi, pivot_bar, ph, color=bear_color, width=2)
                )
                div_labels.append(
                    label.new(
                        pivot_bar,
                        ph,
                        text="Bear",
                        style=label.style_label_down,
                        color=bear_color,
                        textcolor=color.white,
                        size=size.small,
                        tooltip=tip,
                    )
                )
                break
            elif show_hidden and cur_high < prev_px and ph > prev_rsi:
                hid_bear = True
                tip = f"Hidden Bearish Divergence\nPrice: {prev_px:.4g} -> {cur_high:.4g}\nRSI: {prev_rsi:.1f} -> {ph:.1f}"
                div_lines.append(
                    line.new(
                        prev_bar,
                        prev_rsi,
                        pivot_bar,
                        ph,
                        color=color.new(bear_color, 25),
                        width=1,
                        style=line.style_dashed,
                    )
                )
                div_labels.append(
                    label.new(
                        pivot_bar,
                        ph,
                        text="H-Bear",
                        style=label.style_label_down,
                        color=color.new(bear_color, 25),
                        textcolor=color.white,
                        size=size.tiny,
                        tooltip=tip,
                    )
                )
                break
        recent_highs.append((pivot_bar, ph, cur_high))
        if len(recent_highs) > 8:
            recent_highs.pop(0)

    while len(div_lines) > max_keep:
        line.delete(div_lines.pop(0))
    while len(div_labels) > max_keep:
        label.delete(div_labels.pop(0))

    h_ob = hline(70.0, "Overbought", color=color.new(color.rgb(120, 128, 142), 45), linestyle=hline.style_dashed)
    hline(50.0, "Midline", color=color.new(color.rgb(120, 128, 142), 65), linestyle=hline.style_dotted)
    h_os = hline(30.0, "Oversold", color=color.new(color.rgb(120, 128, 142), 45), linestyle=hline.style_dashed)
    fill(h_ob, h_os, color=color.new(rsi_color, 90), title="RSI Zone")

    plot(rsi_val, "RSI", color=rsi_color, linewidth=2)
    div_code = 1.0 if reg_bull else (-1.0 if reg_bear else (0.5 if hid_bull else (-0.5 if hid_bear else 0.0)))
    plot(div_code, "Divergence Signal", display=display.data_window)

    alertcondition(reg_bull, title="Regular Bullish RSI Divergence")
    alertcondition(reg_bear, title="Regular Bearish RSI Divergence")
