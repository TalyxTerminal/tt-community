"""@pyne"""
import builtins

from pynecore.lib import (
    alertcondition,
    bar_index,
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
    yloc,
)
from pynecore.types import Persistent

DESCRIPTION = (
    "Maps swing high/low and equal high/low (EQH/EQL) liquidity pools and flags "
    "wick-pierce reclaim sweeps."
)
CATEGORY = "Price Action"


@script.indicator(
    "Liquidity Sweep Levels",
    shorttitle="Liq Sweep",
    overlay=True,
    behind_chart=False,
    max_lines_count=250,
    max_labels_count=250,
)
def main(
    pivot_length: int = input.int(5, "Swing Pivot Length", minval=2, maxval=30),
    eq_tol_atr: float = input.float(0.35, "Equal High/Low Tolerance (ATR)", minval=0.05, step=0.05),
    max_levels: int = input.int(8, "Max Active Levels per Side", minval=2, maxval=25),
    show_pool_labels: bool = input.bool(True, "Show EQH / EQL / BSL / SSL Labels"),
    bull_color: color.Color = input.color(color.rgb(16, 185, 129), "Bullish Sweep / SSL", group="Colors"),
    bear_color: color.Color = input.color(color.rgb(239, 68, 68), "Bearish Sweep / BSL", group="Colors"),
):
    atr_val = ta.atr(14)
    ph = ta.pivothigh(high, pivot_length, pivot_length)
    pl = ta.pivotlow(low, pivot_length, pivot_length)

    # Active pools: dict(price, bar, line, label, is_eq)
    high_pools: Persistent[list] = []
    low_pools: Persistent[list] = []
    done_lines: Persistent[list] = []
    sweep_labels: Persistent[list] = []

    tol = (atr_val * eq_tol_atr) if not na(atr_val) else 0.0
    piv_bar = bar_index - pivot_length

    # 1. Register new buy-side liquidity (swing high / EQH)
    if not na(ph) and piv_bar >= 0:
        matched_eq = False
        for item in high_pools:
            if math.abs(item["price"] - ph) <= tol:
                matched_eq = True
                item["is_eq"] = True
                if item["label"] is not None:
                    label.set_text(item["label"], "EQH")
                line.set_width(item["line"], 2)
                break
        if not matched_eq:
            ln = line.new(
                piv_bar,
                ph,
                bar_index + 1,
                ph,
                color=color.new(bear_color, 35),
                width=1,
                style=line.style_dotted,
            )
            lb = None
            if show_pool_labels:
                lb = label.new(
                    piv_bar,
                    ph,
                    text="BSL",
                    style=label.style_none,
                    textcolor=color.new(bear_color, 20),
                    size=size.tiny,
                )
            high_pools.append({"price": ph, "bar": piv_bar, "line": ln, "label": lb, "is_eq": False})

    # 2. Register new sell-side liquidity (swing low / EQL)
    if not na(pl) and piv_bar >= 0:
        matched_eq = False
        for item in low_pools:
            if math.abs(item["price"] - pl) <= tol:
                matched_eq = True
                item["is_eq"] = True
                if item["label"] is not None:
                    label.set_text(item["label"], "EQL")
                line.set_width(item["line"], 2)
                break
        if not matched_eq:
            ln = line.new(
                piv_bar,
                pl,
                bar_index + 1,
                pl,
                color=color.new(bull_color, 35),
                width=1,
                style=line.style_dotted,
            )
            lb = None
            if show_pool_labels:
                lb = label.new(
                    piv_bar,
                    pl,
                    text="SSL",
                    style=label.style_none,
                    textcolor=color.new(bull_color, 20),
                    size=size.tiny,
                )
            low_pools.append({"price": pl, "bar": piv_bar, "line": ln, "label": lb, "is_eq": False})

    # 3. Check sweeps and clean breakouts on high pools
    bear_sweep = False
    next_highs = []
    for item in high_pools:
        lvl = item["price"]
        ln = item["line"]
        if high > lvl and close < lvl:
            # Wick pierced above liquidity and reclaimed below -> bearish sweep
            line.set_x2(ln, bar_index)
            line.set_style(ln, line.style_solid)
            line.set_color(ln, bear_color)
            done_lines.append(ln)
            if item["label"] is not None:
                label.delete(item["label"])
            if not bear_sweep:
                tag = "EQH Sweep" if item["is_eq"] else "BSL Sweep"
                sweep_labels.append(
                    label.new(
                        bar_index,
                        high,
                        text=tag,
                        yloc=yloc.abovebar,
                        style=label.style_label_down,
                        color=bear_color,
                        textcolor=color.white,
                        size=size.tiny,
                        tooltip=f"Bearish Liquidity Sweep\nLevel: {lvl:.4g}\nHigh: {high:.4g} | Close: {close:.4g}",
                    )
                )
            bear_sweep = True
        elif close >= lvl:
            # Clean breakout through liquidity without reclaim
            line.set_x2(ln, bar_index)
            line.set_color(ln, color.new(bear_color, 78))
            done_lines.append(ln)
            if item["label"] is not None:
                label.delete(item["label"])
        else:
            line.set_x2(ln, bar_index + 1)
            next_highs.append(item)
    high_pools.clear()
    high_pools.extend(next_highs)

    # 4. Check sweeps and clean breakdowns on low pools
    bull_sweep = False
    next_lows = []
    for item in low_pools:
        lvl = item["price"]
        ln = item["line"]
        if low < lvl and close > lvl:
            # Wick pierced below liquidity and reclaimed above -> bullish sweep
            line.set_x2(ln, bar_index)
            line.set_style(ln, line.style_solid)
            line.set_color(ln, bull_color)
            done_lines.append(ln)
            if item["label"] is not None:
                label.delete(item["label"])
            if not bull_sweep:
                tag = "EQL Sweep" if item["is_eq"] else "SSL Sweep"
                sweep_labels.append(
                    label.new(
                        bar_index,
                        low,
                        text=tag,
                        yloc=yloc.belowbar,
                        style=label.style_label_up,
                        color=bull_color,
                        textcolor=color.white,
                        size=size.tiny,
                        tooltip=f"Bullish Liquidity Sweep\nLevel: {lvl:.4g}\nLow: {low:.4g} | Close: {close:.4g}",
                    )
                )
            bull_sweep = True
        elif close <= lvl:
            line.set_x2(ln, bar_index)
            line.set_color(ln, color.new(bull_color, 78))
            done_lines.append(ln)
            if item["label"] is not None:
                label.delete(item["label"])
        else:
            line.set_x2(ln, bar_index + 1)
            next_lows.append(item)
    low_pools.clear()
    low_pools.extend(next_lows)

    max_lvl_int = builtins.int(max_levels)
    while len(high_pools) > max_lvl_int:
        old = high_pools.pop(0)
        line.delete(old["line"])
        if old["label"] is not None:
            label.delete(old["label"])
    while len(low_pools) > max_lvl_int:
        old = low_pools.pop(0)
        line.delete(old["line"])
        if old["label"] is not None:
            label.delete(old["label"])
    while len(done_lines) > 100:
        line.delete(done_lines.pop(0))
    while len(sweep_labels) > 100:
        label.delete(sweep_labels.pop(0))

    sweep_code = 1.0 if bull_sweep else (-1.0 if bear_sweep else 0.0)
    plot(sweep_code, "Sweep Signal", display=display.data_window)
    plot(len(high_pools), "Active BSL Pools", display=display.data_window)
    plot(len(low_pools), "Active SSL Pools", display=display.data_window)

    alertcondition(bull_sweep, title="Bullish Liquidity Sweep")
    alertcondition(bear_sweep, title="Bearish Liquidity Sweep")
