"""All Weather Macro Portfolio — Custom Allocation Code.

Implements the classic static-target All Weather ETF allocation rebalanced
quarterly:
- 30.0% US:SPY (US Equities)
- 40.0% US:TLT (Long-Term US Treasuries)
- 15.0% US:IEF (Intermediate US Treasuries)
-  7.5% US:GLD (Gold)
-  7.5% US:DBC (Broad Commodities)
"""
from __future__ import annotations

import pandas as pd
import talyx_quant as q

W_SPY = q.param("w_spy", 0.30, min=0.0, max=1.0, step=0.025, label="SPY weight")
W_TLT = q.param("w_tlt", 0.40, min=0.0, max=1.0, step=0.025, label="TLT weight")
W_IEF = q.param("w_ief", 0.15, min=0.0, max=1.0, step=0.025, label="IEF weight")
W_GLD = q.param("w_gld", 0.075, min=0.0, max=1.0, step=0.025, label="GLD weight")
W_DBC = q.param("w_dbc", 0.075, min=0.0, max=1.0, step=0.025, label="DBC weight")


def _canonical_ticker(col: str) -> str:
    """Normalize column names such as 'US:SPY', 'SPY@XNYS', or 'SPY' to 'SPY'."""
    text = str(col).strip()
    if ":" in text:
        text = text.rsplit(":", 1)[-1]
    if "@" in text:
        text = text.split("@", 1)[0]
    return text.upper()


def weights(returns_window: pd.DataFrame, prev_weights: pd.Series, ctx=None) -> pd.Series:
    """Return quarterly All Weather target weights scaled to available budget."""
    budget = float(getattr(ctx, "available_budget", 1.0)) if ctx is not None else 1.0
    cols = list(returns_window.columns)
    if not cols or budget <= 0.0:
        return pd.Series(0.0, index=returns_window.columns, dtype=float)

    target_by_ticker = {
        "SPY": max(0.0, float(W_SPY)),
        "TLT": max(0.0, float(W_TLT)),
        "IEF": max(0.0, float(W_IEF)),
        "GLD": max(0.0, float(W_GLD)),
        "DBC": max(0.0, float(W_DBC)),
    }

    raw = pd.Series(
        [target_by_ticker.get(_canonical_ticker(c), 0.0) for c in cols],
        index=cols,
        dtype=float,
    )
    total = float(raw.sum())
    if total <= 0.0:
        return pd.Series(budget / float(len(cols)), index=cols, dtype=float)
    return budget * (raw / total)
