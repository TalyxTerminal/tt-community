"""Trend-Filtered Inverse-Volatility Risk Parity — Custom Allocation Code.

Computes inverse-volatility weights across risk assets (US:SPY, US:TLT, US:GLD, US:QQQ).
Any risk asset whose cumulative return curve sits below its trailing `trend_window`
simple moving average has its allocated weight routed directly into the defensive
short-Treasury sleeve (`US:SHY`).
"""
from __future__ import annotations

import math

import pandas as pd
import talyx_quant as q

VOL_WINDOW = q.param("vol_window", 60, min=20, max=252, step=5, label="Volatility window (obs)")
TREND_WINDOW = q.param("trend_window", 200, min=50, max=252, step=10, label="Trend SMA window (obs)")

DEFENSIVE_TICKER = "SHY"


def _canonical_ticker(col: str) -> str:
    text = str(col).strip()
    if ":" in text:
        text = text.rsplit(":", 1)[-1]
    if "@" in text:
        text = text.split("@", 1)[0]
    return text.upper()


def weights(returns_window: pd.DataFrame, prev_weights: pd.Series, ctx=None) -> pd.Series:
    """Return inverse-vol risk parity weights with downtrending sleeves routed to SHY."""
    budget = float(getattr(ctx, "available_budget", 1.0)) if ctx is not None else 1.0
    cols = list(returns_window.columns)
    out = pd.Series(0.0, index=cols, dtype=float)
    if not cols or budget <= 0.0:
        return out

    defensive_col = next((c for c in cols if _canonical_ticker(c) == DEFENSIVE_TICKER), None)
    risk_cols = [c for c in cols if c != defensive_col]
    if not risk_cols:
        if defensive_col is not None:
            out[defensive_col] = budget
        return out

    vol_n = min(len(returns_window), max(5, int(VOL_WINDOW)))
    trend_n = min(len(returns_window), max(5, int(TREND_WINDOW)))

    vol_slice = returns_window[risk_cols].tail(vol_n)
    vols = vol_slice.std(ddof=1).replace(0.0, float("nan"))
    inv_vol = (1.0 / vols).replace([float("inf"), float("-inf")], float("nan")).fillna(0.0)
    total_iv = float(inv_vol.sum())
    if total_iv <= 0.0:
        base_weights = pd.Series(budget / float(len(risk_cols)), index=risk_cols, dtype=float)
    else:
        base_weights = budget * (inv_vol / total_iv)

    defensive_bucket = 0.0
    for col in risk_cols:
        w = float(base_weights[col])
        if not math.isfinite(w) or w <= 0.0:
            continue
        series = returns_window[col].tail(trend_n)
        wealth = (1.0 + series).cumprod()
        sma_val = float(wealth.mean())
        last_val = float(wealth.iloc[-1])
        if math.isfinite(sma_val) and math.isfinite(last_val) and last_val > sma_val:
            out[col] = w
        else:
            defensive_bucket += w

    if defensive_col is not None:
        out[defensive_col] = defensive_bucket
    return out
