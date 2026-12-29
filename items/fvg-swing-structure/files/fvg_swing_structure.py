"""@pyne"""
import builtins

from pynecore.lib import (
    alertcondition,
    bar_index,
    box,
    close,
    color,
    display,
    high,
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
from pynecore.types import Persistent

DESCRIPTION = (
    "Three-bar Fair Value Gaps extended until price mitigation paired with "
    "swing-high/low Break of Structure (BOS) and Change of Character (CHoCH) markers."
)
CATEGORY = "Price Action"


@script.indicator(
    "Fair Value Gap & Swing Structure",
    shorttitle="FVG & BOS",
    overlay=True,
    behind_chart=False,
    max_boxes_count=300,
    max_lines_count=300,
    max_labels_count=300,
)
def main(
    swing_length: int = input.int(5, "Swing Pivot Length", minval=2, maxval=30),
    min_gap_atr: float = input.float(0.25, "Min Gap Size (ATR)", minval=0.0, step=0.05),
    mitigate_at_mid: bool = input.bool(False, "Mitigate FVG at 50% Midpoint"),
    max_active_fvg: int = input.int(12, "Max Active FVG Zones", minval=2, maxval=50),
    keep_mitigated: int = input.int(10, "Keep Mitigated FVG Zones", minval=0, maxval=40),
    show_structure: bool = input.bool(True, "Show BOS / CHoCH"),
    bull_color: color.Color = input.color(color.rgb(16, 185, 129), "Bullish Color", group="Colors"),
    bear_color: color.Color = input.color(color.rgb(239, 68, 68), "Bearish Color", group="Colors"),
):
    atr_val = ta.atr(14)
    ph = ta.pivothigh(high, swing_length, swing_length)
    pl = ta.pivotlow(low, swing_length, swing_length)

    # Active and mitigated FVG records: dict(box, top, bottom, mid, dir, mitigated)
    active_fvgs: Persistent[list] = []
    done_fvgs: Persistent[list] = []

    # Swing structure tracking
    sh_price: Persistent[float] = na(float)
    sh_bar: Persistent[int] = -1
    sh_broken: Persistent[bool] = False
    sl_price: Persistent[float] = na(float)
    sl_bar: Persistent[int] = -1
    sl_broken: Persistent[bool] = False
    trend_bias: Persistent[int] = 0
    struct_lines: Persistent[list] = []
    struct_labels: Persistent[list] = []

    # 1. Detect new 3-bar Fair Value Gaps
    min_gap = (atr_val * min_gap_atr) if not na(atr_val) else 0.0
    if bar_index >= 2:
        h2 = high[2]
        l2 = low[2]
        if not na(h2) and low > h2 and (low - h2) >= min_gap:
            top_v = low
            bot_v = h2
            mid_v = (top_v + bot_v) / 2.0
            bx = box.new(
                bar_index - 2,
                top_v,
                bar_index + 1,
                bot_v,
                border_color=color.new(bull_color, 45),
                bgcolor=color.new(bull_color, 84),
                border_width=1,
            )
            active_fvgs.append({"box": bx, "top": top_v, "bot": bot_v, "mid": mid_v, "dir": 1})
        elif not na(l2) and high < l2 and (l2 - high) >= min_gap:
            top_v = l2
            bot_v = high
            mid_v = (top_v + bot_v) / 2.0
            bx = box.new(
                bar_index - 2,
                top_v,
                bar_index + 1,
                bot_v,
                border_color=color.new(bear_color, 45),
                bgcolor=color.new(bear_color, 84),
                border_width=1,
            )
            active_fvgs.append({"box": bx, "top": top_v, "bot": bot_v, "mid": mid_v, "dir": -1})

    # 2. Extend active FVG boxes and check mitigation
    still_active = []
    for item in active_fvgs:
        bx = item["box"]
        d = item["dir"]
        trig = item["mid"] if mitigate_at_mid else (item["bot"] if d == 1 else item["top"])
        filled = (low <= trig) if d == 1 else (high >= trig)
        if filled:
            box.set_right(bx, bar_index)
            base_c = bull_color if d == 1 else bear_color
            box.set_bgcolor(bx, color.new(base_c, 94))
            box.set_border_color(bx, color.new(base_c, 75))
            box.set_border_style(bx, line.style_dashed)
            done_fvgs.append(bx)
        else:
            box.set_right(bx, bar_index + 1)
            still_active.append(item)

    active_fvgs.clear()
    active_fvgs.extend(still_active)

    max_act_int = builtins.int(max_active_fvg)
    while len(active_fvgs) > max_act_int:
        old = active_fvgs.pop(0)
        box.delete(old["box"])

    keep_mit_int = builtins.int(keep_mitigated)
    while len(done_fvgs) > keep_mit_int:
        old_bx = done_fvgs.pop(0)
        box.delete(old_bx)

    # 3. Update latest swing high / swing low pivots
    if not na(ph):
        sh_price = ph
        sh_bar = bar_index - swing_length
        sh_broken = False
    if not na(pl):
        sl_price = pl
        sl_bar = bar_index - swing_length
        sl_broken = False

    bull_break = False
    bear_break = False

    if not na(sh_price) and not sh_broken and close > sh_price:
        bull_break = True
        is_choch = trend_bias == -1
        tag = "CHoCH" if is_choch else "BOS"
        trend_bias = 1
        sh_broken = True
        if show_structure and sh_bar >= 0:
            mid_x = builtins.int((sh_bar + bar_index) / 2)
            ln = line.new(
                sh_bar,
                sh_price,
                bar_index,
                sh_price,
                color=bull_color,
                width=2 if is_choch else 1,
                style=line.style_solid if is_choch else line.style_dashed,
            )
            lb = label.new(
                mid_x,
                sh_price,
                text=tag,
                style=label.style_label_down,
                color=color.new(bull_color, 15),
                textcolor=color.white,
                size=size.tiny,
                tooltip=f"Bullish {tag} at {sh_price:.4g}",
            )
            struct_lines.append(ln)
            struct_labels.append(lb)

    if not na(sl_price) and not sl_broken and close < sl_price:
        bear_break = True
        is_choch = trend_bias == 1
        tag = "CHoCH" if is_choch else "BOS"
        trend_bias = -1
        sl_broken = True
        if show_structure and sl_bar >= 0:
            mid_x = builtins.int((sl_bar + bar_index) / 2)
            ln = line.new(
                sl_bar,
                sl_price,
                bar_index,
                sl_price,
                color=bear_color,
                width=2 if is_choch else 1,
                style=line.style_solid if is_choch else line.style_dashed,
            )
            lb = label.new(
                mid_x,
                sl_price,
                text=tag,
                style=label.style_label_up,
                color=color.new(bear_color, 15),
                textcolor=color.white,
                size=size.tiny,
                tooltip=f"Bearish {tag} at {sl_price:.4g}",
            )
            struct_lines.append(ln)
            struct_labels.append(lb)

    while len(struct_lines) > 120:
        line.delete(struct_lines.pop(0))
    while len(struct_labels) > 120:
        label.delete(struct_labels.pop(0))

    plot(trend_bias, "Structure Bias", display=display.data_window)
    plot(len(active_fvgs), "Active FVG Count", display=display.data_window)

    alertcondition(bull_break, title="Bullish Structure Break (BOS/CHoCH)")
    alertcondition(bear_break, title="Bearish Structure Break (BOS/CHoCH)")
