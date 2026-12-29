"""Low-Volatility Positive Momentum Blend — Custom Allocation Code.

Asset-agnostic adaptive allocator:
1. Computes cumulative momentum over `mom_window` bars (skipping the last `skip_recent` bars).
2. Keeps only assets with strictly positive absolute momentum, taking up to the top
   `top_fraction` of the pool (default 50%).
3. Weights selected assets inversely to their `vol_window`-day realized volatility,
   enforcing a per-asset weight cap (`max_asset_weight`) via iterative water-filling.
4. Holds cash (0% allocation) if no asset has positive momentum.
"""
from __future__ import annotations

import math

import pandas as pd
import talyx_quant as q

MOM_WINDOW = q.param("mom_window", 126, min=20, max=252, step=21, label="Momentum window (obs)")
SKIP_RECENT = q.param("skip_recent", 5, min=0, max=21, step=1, label="Skip recent bars")
VOL_WINDOW = q.param("vol_window", 60, min=10, max=252, step=5, label="Volatility window (obs)")
TOP_FRACTION = q.param("top_fraction", 0.50, min=0.20, max=1.00, step=0.05, label="Top momentum share")
MAX_ASSET_WEIGHT = q.param("max_asset_weight", 0.40, min=0.10, max=1.00, step=0.05, label="Max single-asset weight")


def _cap_and_redistribute(raw_weights: pd.Series, budget: float, cap: float) -> pd.Series:
    """Scale positive weights to `budget` while respecting a per-asset upper `cap`."""
    w = raw_weights.clip(lower=0.0).astype(float).copy()
    if w.sum() <= 0.0 or budget <= 0.0:
        return pd.Series(0.0, index=w.index, dtype=float)
    eff_cap = max(float(cap), 0.0)
    if eff_cap <= 0.0:
        return pd.Series(0.0, index=w.index, dtype=float)

    # If even capping every selected asset cannot reach budget, cap each and leave remainder in cash.
    if eff_cap * len(w) <= budget + 1e-12:
        return pd.Series(eff_cap, index=w.index, dtype=float)

    w = w * (budget / float(w.sum()))
    locked = pd.Series(False, index=w.index)
    for _ in range(len(w) + 1):
        over = (~locked) & (w > eff_cap + 1e-12)
        if not over.any():
            break
        w.loc[over] = eff_cap
        locked.loc[over] = True
        remaining_budget = budget - float(w.loc[locked].sum())
        free = ~locked
        free_sum = float(w.loc[free].sum())
        if remaining_budget <= 0.0 or free_sum <= 0.0:
            w.loc[free] = 0.0
            break
        w.loc[free] = w.loc[free] * (remaining_budget / free_sum)
    return w


def weights(returns_window: pd.DataFrame, prev_weights: pd.Series, ctx=None) -> pd.Series:
    """Select top-half positive-momentum assets and allocate by capped inverse volatility."""
    budget = float(getattr(ctx, "available_budget", 1.0)) if ctx is not None else 1.0
    cols = list(returns_window.columns)
    out = pd.Series(0.0, index=cols, dtype=float)
    n_obs = len(returns_window)
    if not cols or n_obs < 5 or budget <= 0.0:
        return out

    skip = min(max(0, int(SKIP_RECENT)), max(0, n_obs - 2))
    mom_end = n_obs - skip
    mom_start = max(0, mom_end - max(5, int(MOM_WINDOW)))
    mom_slice = returns_window.iloc[mom_start:mom_end]
    mom_scores = (1.0 + mom_slice).prod(axis=0) - 1.0

    # Keep only assets with finite, strictly positive absolute momentum.
    positive = [
        (float(mom_scores[c]), c)
        for c in cols
        if math.isfinite(float(mom_scores[c])) and float(mom_scores[c]) > 0.0
    ]
    if not positive:
        return out

    positive.sort(key=lambda pair: (-pair[0], pair[1]))
    top_k = max(1, int(math.ceil(len(cols) * float(TOP_FRACTION))))
    chosen = [c for _, c in positive[:top_k]]

    vol_n = min(n_obs, max(5, int(VOL_WINDOW)))
    vol_slice = returns_window[chosen].tail(vol_n)
    vols = vol_slice.std(ddof=1).replace(0.0, float("nan"))
    inv_vol = (1.0 / vols).replace([float("inf"), float("-inf")], float("nan")).fillna(0.0)
    if float(inv_vol.sum()) <= 0.0:
        inv_vol = pd.Series(1.0, index=chosen, dtype=float)

    allocated = _cap_and_redistribute(inv_vol, budget=budget, cap=float(MAX_ASSET_WEIGHT))
    for col, val in allocated.items():
        out[col] = float(val)
    return out
