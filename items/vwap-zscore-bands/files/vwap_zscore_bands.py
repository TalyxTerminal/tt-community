"""@pyne"""
from enum import StrEnum

from pynecore.lib import (
    close,
    color,
    display,
    fill,
    hlc3,
    input,
    na,
    plot,
    script,
    ta,
    timeframe,
)

DESCRIPTION = (
    "Session-anchored Volume Weighted Average Price (VWAP) with +/-1, +/-2, "
    "and +/-3 volume-weighted standard deviation bands and Z-score readout."
)
CATEGORY = "Volume"


class AnchorMode(StrEnum):
    AUTO = "Auto"
    DAILY = "D"
    WEEKLY = "W"
    MONTHLY = "M"


@script.indicator("VWAP Z-Score Bands", shorttitle="VWAP Bands", overlay=True)
def main(
    anchor: AnchorMode = input.enum(AnchorMode.AUTO, "Anchor Period"),
    show_band_1: bool = input.bool(True, "Show +/-1 Sigma Bands", group="Bands"),
    mult_1: float = input.float(1.0, "Band 1 Multiplier", minval=0.1, step=0.1, group="Bands"),
    show_band_2: bool = input.bool(True, "Show +/-2 Sigma Bands", group="Bands"),
    mult_2: float = input.float(2.0, "Band 2 Multiplier", minval=0.1, step=0.1, group="Bands"),
    show_band_3: bool = input.bool(True, "Show +/-3 Sigma Bands", group="Bands"),
    mult_3: float = input.float(3.0, "Band 3 Multiplier", minval=0.1, step=0.1, group="Bands"),
    vwap_color: color.Color = input.color(color.rgb(59, 130, 246), "VWAP Color", group="Colors"),
    band1_color: color.Color = input.color(color.rgb(16, 185, 129), "+/-1 Sigma Color", group="Colors"),
    band2_color: color.Color = input.color(color.rgb(245, 158, 11), "+/-2 Sigma Color", group="Colors"),
    band3_color: color.Color = input.color(color.rgb(239, 68, 68), "+/-3 Sigma Color", group="Colors"),
):
    chg_d = timeframe.change("D")
    chg_w = timeframe.change("W")
    chg_m = timeframe.change("M")

    cur_sec = timeframe.in_seconds()
    if anchor == AnchorMode.AUTO:
        if cur_sec < 86400:
            is_new = chg_d
        elif cur_sec < 604800:
            is_new = chg_w
        else:
            is_new = chg_m
    elif anchor == AnchorMode.DAILY:
        is_new = chg_d
    elif anchor == AnchorMode.WEEKLY:
        is_new = chg_w
    else:
        is_new = chg_m

    vwap_val, upper_raw, _ = ta.vwap(hlc3, is_new, 1.0)
    dev = upper_raw - vwap_val

    plot(vwap_val, "VWAP", color=vwap_color, linewidth=2)

    d1 = display.all if show_band_1 else display.none
    u1 = plot(vwap_val + dev * mult_1, "+1 Sigma", color=color.new(band1_color, 25), linewidth=1, display=d1)
    l1 = plot(vwap_val - dev * mult_1, "-1 Sigma", color=color.new(band1_color, 25), linewidth=1, display=d1)
    fill(u1, l1, color=color.new(band1_color, 92), title="1 Sigma Fill", display=d1)

    d2 = display.all if show_band_2 else display.none
    u2 = plot(vwap_val + dev * mult_2, "+2 Sigma", color=color.new(band2_color, 25), linewidth=1, display=d2)
    l2 = plot(vwap_val - dev * mult_2, "-2 Sigma", color=color.new(band2_color, 25), linewidth=1, display=d2)
    fill(u2, u1, color=color.new(band2_color, 93), title="Upper 1-2 Sigma Fill", display=d2)
    fill(l1, l2, color=color.new(band2_color, 93), title="Lower 1-2 Sigma Fill", display=d2)

    d3 = display.all if show_band_3 else display.none
    u3 = plot(vwap_val + dev * mult_3, "+3 Sigma", color=color.new(band3_color, 25), linewidth=1, display=d3)
    l3 = plot(vwap_val - dev * mult_3, "-3 Sigma", color=color.new(band3_color, 25), linewidth=1, display=d3)
    fill(u3, u2, color=color.new(band3_color, 94), title="Upper 2-3 Sigma Fill", display=d3)
    fill(l2, l3, color=color.new(band3_color, 94), title="Lower 2-3 Sigma Fill", display=d3)

    z_score = (close - vwap_val) / dev if (not na(vwap_val) and not na(dev) and dev > 0.0) else 0.0
    plot(z_score, "VWAP Z-Score", display=display.data_window)
