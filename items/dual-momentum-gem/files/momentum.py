"""Helper module for Global Equities Dual Momentum (GEM).

Declares tunable parameters and pure point-in-time momentum selection logic
kept separate from the execution entry point (`main.py`).
"""
from __future__ import annotations

import math

import talyx_quant as q

LOOKBACK_BARS = q.param(
    "lookback_bars",
    252,
    min=60,
    max=504,
    step=21,
    label="Momentum lookback (trading days)",
)
TARGET_WEIGHT = q.param(
    "target_weight",
    0.98,
    min=0.10,
    max=1.00,
    step=0.02,
    label="Target allocation weight",
)


def trailing_return(closes, lookback: int) -> float | None:
    """Compute causal trailing return from a PIT-adjusted close array."""
    if closes is None or len(closes) < lookback + 1:
        return None
    start = float(closes[-(lookback + 1)])
    end = float(closes[-1])
    if not (math.isfinite(start) and math.isfinite(end)) or start <= 0.0:
        return None
    return (end / start) - 1.0


def select_gem_target(
    returns_map: dict[str, float],
    *,
    us_equity: str,
    intl_equity: str,
    cash_proxy: str,
    defensive_bond: str,
) -> tuple[str, str]:
    """Select the single GEM holding and regime label from trailing returns."""
    r_us = returns_map[us_equity]
    r_intl = returns_map[intl_equity]
    r_cash = returns_map[cash_proxy]

    best_equity = us_equity if r_us >= r_intl else intl_equity
    best_ret = max(r_us, r_intl)
    if best_ret > r_cash:
        return best_equity, f"risk_on:{best_equity}"
    return defensive_bond, f"defensive:{defensive_bond}"
