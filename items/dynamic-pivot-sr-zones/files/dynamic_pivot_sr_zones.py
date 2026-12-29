"""@pyne"""
import builtins

from pynecore.lib import (
    bar_index,
    barstate,
    box,
    close,
    color,
    display,
    high,
    input,
    label,
    line,
    low,
    math,
    na,
    plot,
    script,
    size,
    ta,
)
from pynecore.types import Persistent

DESCRIPTION = (
    "Clusters recent multi-swing pivot highs and lows into dynamic horizontal "
    "support and resistance zones colored relative to current price."
)
CATEGORY = "Support & Resistance"


@script.indicator(
    "Dynamic Pivot S/R Zones",
    shorttitle="Pivot S/R",
    overlay=True,
    behind_chart=False,
    max_boxes_count=120,
    max_lines_count=120,
    max_labels_count=120,
)
def main(
    left_bars: int = input.int(8, "Pivot Left Bars", minval=2, maxval=30),
    right_bars: int = input.int(8, "Pivot Right Bars", minval=2, maxval=30),
    max_pivots: int = input.int(28, "Pivot Memory Count", minval=6, maxval=60),
    zone_width_atr: float = input.float(0.6, "Cluster Width (ATR)", minval=0.1, step=0.05),
    max_zones: int = input.int(6, "Max Zones Shown", minval=2, maxval=14),
    support_color: color.Color = input.color(color.rgb(16, 185, 129), "Support Zone", group="Colors"),
    resistance_color: color.Color = input.color(color.rgb(239, 68, 68), "Resistance Zone", group="Colors"),
    active_color: color.Color = input.color(color.rgb(245, 158, 11), "Active / Flip Zone", group="Colors"),
):
    atr_val = ta.atr(14)
    ph = ta.pivothigh(high, left_bars, right_bars)
    pl = ta.pivotlow(low, left_bars, right_bars)

    # Stored pivots: (price, bar_idx)
    pivots: Persistent[list] = []
    drawn_boxes: Persistent[list] = []
    drawn_lines: Persistent[list] = []
    drawn_labels: Persistent[list] = []

    piv_bar = bar_index - right_bars
    piv_changed = False
    if not na(ph) and piv_bar >= 0:
        pivots.append((ph, piv_bar))
        piv_changed = True
    if not na(pl) and piv_bar >= 0:
        pivots.append((pl, piv_bar))
        piv_changed = True

    max_p_int = builtins.int(max_pivots)
    while len(pivots) > max_p_int:
        pivots.pop(0)

    # Build clustered zones whenever pivots update or on the latest bar
    nearest_res = na(float)
    nearest_sup = na(float)
    band = (atr_val * zone_width_atr) if (not na(atr_val) and atr_val > 0.0) else (close * 0.005)
    half_min = band * 0.35

    clusters: list = []
    if len(pivots) > 0 and (piv_changed or barstate.islast):
        for p_val, p_bar in pivots:
            merged = False
            for cl in clusters:
                if math.abs(p_val - cl["mid"]) <= band:
                    cl["top"] = builtins.max(cl["top"], p_val)
                    cl["bot"] = builtins.min(cl["bot"], p_val)
                    cl["sum"] = cl["sum"] + p_val
                    cl["touches"] = cl["touches"] + 1
                    cl["mid"] = cl["sum"] / cl["touches"]
                    cl["first"] = builtins.min(cl["first"], p_bar)
                    cl["last"] = builtins.max(cl["last"], p_bar)
                    merged = True
                    break
            if not merged:
                clusters.append({
                    "top": p_val,
                    "bot": p_val,
                    "sum": p_val,
                    "mid": p_val,
                    "touches": 1,
                    "first": p_bar,
                    "last": p_bar,
                })

        # Score zones by touches and proximity to current price
        scored = []
        for cl in clusters:
            dist_norm = math.abs(cl["mid"] - close) / band if band > 0.0 else 0.0
            score = cl["touches"] * 2.5 - dist_norm * 0.35
            scored.append((score, cl))
        scored.sort(key=lambda pair: pair[0], reverse=True)

        max_z_int = builtins.int(max_zones)
        selected = [pair[1] for pair in scored[:max_z_int]]

        # Compute nearest support and resistance for data window
        for cl in selected:
            if cl["mid"] > close:
                if na(nearest_res) or cl["mid"] < nearest_res:
                    nearest_res = cl["mid"]
            elif cl["mid"] < close:
                if na(nearest_sup) or cl["mid"] > nearest_sup:
                    nearest_sup = cl["mid"]

        if barstate.islast:
            for item in drawn_boxes:
                box.delete(item)
            for item in drawn_lines:
                line.delete(item)
            for item in drawn_labels:
                label.delete(item)
            drawn_boxes.clear()
            drawn_lines.clear()
            drawn_labels.clear()

            right_edge = bar_index + 6
            for cl in selected:
                z_top = builtins.max(cl["top"], cl["mid"] + half_min)
                z_bot = builtins.min(cl["bot"], cl["mid"] - half_min)
                z_mid = (z_top + z_bot) / 2.0
                touches = cl["touches"]
                if close < z_bot:
                    z_col = resistance_color
                    prefix = "R"
                elif close > z_top:
                    z_col = support_color
                    prefix = "S"
                else:
                    z_col = active_color
                    prefix = "S/R"
                strength_transp = 78 if touches >= 3 else (84 if touches == 2 else 89)
                bx = box.new(
                    cl["first"],
                    z_top,
                    right_edge,
                    z_bot,
                    border_color=color.new(z_col, 45),
                    bgcolor=color.new(z_col, strength_transp),
                    border_width=1,
                )
                ml = line.new(
                    cl["first"],
                    z_mid,
                    right_edge,
                    z_mid,
                    color=color.new(z_col, 35),
                    width=1,
                    style=line.style_dashed,
                )
                lb = label.new(
                    right_edge,
                    z_mid,
                    text=f"{prefix} ({touches})",
                    style=label.style_label_left,
                    color=color.new(z_col, 15),
                    textcolor=color.white,
                    size=size.tiny,
                    tooltip=f"{prefix} Zone ({touches} pivot touches)\nRange: {z_bot:.4g} - {z_top:.4g}",
                )
                drawn_boxes.append(bx)
                drawn_lines.append(ml)
                drawn_labels.append(lb)

    plot(nearest_res, "Nearest Resistance", display=display.data_window)
    plot(nearest_sup, "Nearest Support", display=display.data_window)
    plot(len(pivots), "Tracked Pivots", display=display.data_window)
