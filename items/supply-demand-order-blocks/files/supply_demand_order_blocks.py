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
    line,
    low,
    math,
    na,
    open,
    plot,
    script,
    size,
    ta,
)
from pynecore.types import Persistent, Series

DESCRIPTION = (
    "Highlights the last opposing candle before a strong ATR-filtered impulsive "
    "breakout as a Demand or Supply zone, tracking retests and mitigation."
)
CATEGORY = "Price Action"


@script.indicator(
    "Supply & Demand Order Blocks",
    shorttitle="Order Blocks",
    overlay=True,
    behind_chart=False,
    max_boxes_count=200,
    max_lines_count=200,
)
def main(
    swing_length: int = input.int(10, "Breakout Lookback", minval=3, maxval=50),
    impulse_atr: float = input.float(0.6, "Min Impulse Body (ATR)", minval=0.1, step=0.05),
    candle_lookback: int = input.int(15, "Opposing Candle Search Bars", minval=2, maxval=40),
    body_only: bool = input.bool(False, "Use Candle Body Instead of Full Wick"),
    max_zones: int = input.int(8, "Max Active Zones per Side", minval=1, maxval=25),
    hide_mitigated: bool = input.bool(False, "Delete Mitigated Zones"),
    demand_color: color.Color = input.color(color.rgb(16, 185, 129), "Demand Zone", group="Colors"),
    supply_color: color.Color = input.color(color.rgb(239, 68, 68), "Supply Zone", group="Colors"),
):
    atr_val = ta.atr(14)
    roll_high: Series[float] = ta.highest(high, swing_length)
    roll_low: Series[float] = ta.lowest(low, swing_length)
    prev_high = roll_high[1]
    prev_low = roll_low[1]

    # Ring buffer of recent candles: (bar_idx, o, h, l, c)
    candle_buf: Persistent[list] = []
    # Zones: dict(box, mid_line, top, bot, dir, origin_bar, tested)
    demand_zones: Persistent[list] = []
    supply_zones: Persistent[list] = []
    mitigated_boxes: Persistent[list] = []
    mitigated_lines: Persistent[list] = []
    last_demand_bar: Persistent[int] = -1
    last_supply_bar: Persistent[int] = -1

    body = math.abs(close - open)
    is_bull_impulse = (
        not na(atr_val)
        and atr_val > 0.0
        and close > open
        and body >= atr_val * impulse_atr
        and not na(prev_high)
        and close > prev_high
    )
    is_bear_impulse = (
        not na(atr_val)
        and atr_val > 0.0
        and close < open
        and body >= atr_val * impulse_atr
        and not na(prev_low)
        and close < prev_low
    )

    look_int = builtins.int(candle_lookback)
    new_demand = False
    new_supply = False

    if is_bull_impulse and len(candle_buf) > 0:
        found = None
        start_i = len(candle_buf) - 1
        stop_i = builtins.max(-1, start_i - look_int)
        for idx in range(start_i, stop_i, -1):
            rec = candle_buf[idx]
            if rec[4] < rec[1]:  # bearish candle before bullish impulse
                found = rec
                break
        if found is not None and found[0] != last_demand_bar:
            b_idx, b_o, b_h, b_l, b_c = found
            top_v = b_o if body_only else b_h
            bot_v = b_c if body_only else b_l
            mid_v = (top_v + bot_v) / 2.0
            bx = box.new(
                b_idx,
                top_v,
                bar_index + 2,
                bot_v,
                border_color=color.new(demand_color, 35),
                bgcolor=color.new(demand_color, 82),
                border_width=1,
                text="Demand",
                text_color=demand_color,
                text_size=size.tiny,
            )
            ml = line.new(
                b_idx,
                mid_v,
                bar_index + 2,
                mid_v,
                color=color.new(demand_color, 55),
                width=1,
                style=line.style_dotted,
            )
            demand_zones.append({"box": bx, "line": ml, "top": top_v, "bot": bot_v, "origin": b_idx, "tested": False})
            last_demand_bar = b_idx
            new_demand = True

    if is_bear_impulse and len(candle_buf) > 0:
        found = None
        start_i = len(candle_buf) - 1
        stop_i = builtins.max(-1, start_i - look_int)
        for idx in range(start_i, stop_i, -1):
            rec = candle_buf[idx]
            if rec[4] > rec[1]:  # bullish candle before bearish impulse
                found = rec
                break
        if found is not None and found[0] != last_supply_bar:
            b_idx, b_o, b_h, b_l, b_c = found
            top_v = b_c if body_only else b_h
            bot_v = b_o if body_only else b_l
            mid_v = (top_v + bot_v) / 2.0
            bx = box.new(
                b_idx,
                top_v,
                bar_index + 2,
                bot_v,
                border_color=color.new(supply_color, 35),
                bgcolor=color.new(supply_color, 82),
                border_width=1,
                text="Supply",
                text_color=supply_color,
                text_size=size.tiny,
            )
            ml = line.new(
                b_idx,
                mid_v,
                bar_index + 2,
                mid_v,
                color=color.new(supply_color, 55),
                width=1,
                style=line.style_dotted,
            )
            supply_zones.append({"box": bx, "line": ml, "top": top_v, "bot": bot_v, "origin": b_idx, "tested": False})
            last_supply_bar = b_idx
            new_supply = True

    # Update Demand zones
    next_demand = []
    for item in demand_zones:
        bx = item["box"]
        ml = item["line"]
        if close < item["bot"] and bar_index > item["origin"] + 1:
            if hide_mitigated:
                box.delete(bx)
                line.delete(ml)
            else:
                box.set_right(bx, bar_index)
                line.set_x2(ml, bar_index)
                box.set_bgcolor(bx, color.new(demand_color, 94))
                box.set_border_color(bx, color.new(demand_color, 78))
                box.set_border_style(bx, line.style_dashed)
                box.set_text(bx, "Mitigated")
                mitigated_boxes.append(bx)
                mitigated_lines.append(ml)
        else:
            if not item["tested"] and bar_index > item["origin"] + 1 and low <= item["top"]:
                item["tested"] = True
                box.set_bgcolor(bx, color.new(demand_color, 88))
                box.set_text(bx, "Demand (Tested)")
            box.set_right(bx, bar_index + 2)
            line.set_x2(ml, bar_index + 2)
            next_demand.append(item)
    demand_zones.clear()
    demand_zones.extend(next_demand)

    # Update Supply zones
    next_supply = []
    for item in supply_zones:
        bx = item["box"]
        ml = item["line"]
        if close > item["top"] and bar_index > item["origin"] + 1:
            if hide_mitigated:
                box.delete(bx)
                line.delete(ml)
            else:
                box.set_right(bx, bar_index)
                line.set_x2(ml, bar_index)
                box.set_bgcolor(bx, color.new(supply_color, 94))
                box.set_border_color(bx, color.new(supply_color, 78))
                box.set_border_style(bx, line.style_dashed)
                box.set_text(bx, "Mitigated")
                mitigated_boxes.append(bx)
                mitigated_lines.append(ml)
        else:
            if not item["tested"] and bar_index > item["origin"] + 1 and high >= item["bot"]:
                item["tested"] = True
                box.set_bgcolor(bx, color.new(supply_color, 88))
                box.set_text(bx, "Supply (Tested)")
            box.set_right(bx, bar_index + 2)
            line.set_x2(ml, bar_index + 2)
            next_supply.append(item)
    supply_zones.clear()
    supply_zones.extend(next_supply)

    max_z = builtins.int(max_zones)
    while len(demand_zones) > max_z:
        old = demand_zones.pop(0)
        box.delete(old["box"])
        line.delete(old["line"])
    while len(supply_zones) > max_z:
        old = supply_zones.pop(0)
        box.delete(old["box"])
        line.delete(old["line"])
    while len(mitigated_boxes) > 12:
        box.delete(mitigated_boxes.pop(0))
    while len(mitigated_lines) > 12:
        line.delete(mitigated_lines.pop(0))

    # Append current candle to ring buffer
    candle_buf.append((bar_index, open, high, low, close))
    if len(candle_buf) > 50:
        candle_buf.pop(0)

    nearest_dem = demand_zones[-1]["top"] if len(demand_zones) > 0 else na(float)
    nearest_sup = supply_zones[-1]["bot"] if len(supply_zones) > 0 else na(float)
    plot(len(demand_zones), "Active Demand Count", display=display.data_window)
    plot(len(supply_zones), "Active Supply Count", display=display.data_window)
    plot(nearest_dem, "Latest Demand Top", display=display.data_window)
    plot(nearest_sup, "Latest Supply Bottom", display=display.data_window)

    alertcondition(new_demand, title="New Demand Order Block")
    alertcondition(new_supply, title="New Supply Order Block")
