"""Volatility-Targeted Multi-Asset CTA Trend Strategy.

Combines a 3-horizon EMA trend ensemble ((20, 60), (40, 120), (60, 200)) with
inverse-volatility risk budgeting and portfolio-level ex-ante covariance
volatility targeting (`target_vol_pct`, default 12% annualized).
"""
from __future__ import annotations

import math

import numpy as np
import talyx_quant as q

TARGET_VOL_PCT = q.param("target_vol_pct", 12.0, min=4.0, max=35.0, step=1.0, label="Target portfolio vol (%)")
VOL_WINDOW = q.param("vol_window", 60, min=20, max=252, step=5, label="Volatility window (bars)")
REBALANCE_EVERY = q.param("rebalance_every", 5, min=1, max=21, step=1, label="Rebalance every N bars")
MAX_GROSS = q.param("max_gross", 0.98, min=0.20, max=2.00, step=0.05, label="Max gross exposure")
MAX_ASSET_WEIGHT = q.param("max_asset_weight", 0.45, min=0.10, max=1.00, step=0.05, label="Max single-asset weight")
ALLOW_SHORT = q.param("allow_short", False, label="Allow short trend signals")

EMA_PAIRS = ((20, 60), (40, 120), (60, 200))


class VolTargetedCtaTrend(q.Strategy):
    def on_start(self, ctx):
        self.target_vol = float(ctx.params.get("target_vol_pct", TARGET_VOL_PCT)) / 100.0
        self.vol_window = int(ctx.params.get("vol_window", VOL_WINDOW))
        self.rebalance_every = int(ctx.params.get("rebalance_every", REBALANCE_EVERY))
        self.max_gross = float(ctx.params.get("max_gross", MAX_GROSS))
        self.max_asset_weight = float(ctx.params.get("max_asset_weight", MAX_ASSET_WEIGHT))
        self.allow_short = bool(ctx.params.get("allow_short", ALLOW_SHORT))

        windows = sorted({w for pair in EMA_PAIRS for w in pair})
        for w in windows:
            ctx.indicators.ema(f"ema_{w}", w)
        self._bar_count = 0

    def _trend_score(self, ctx, sym: str) -> float | None:
        votes = 0.0
        for fast_w, slow_w in EMA_PAIRS:
            f = ctx.indicator(f"ema_{fast_w}", sym)
            s = ctx.indicator(f"ema_{slow_w}", sym)
            if not (math.isfinite(f) and math.isfinite(s)):
                return None
            if f > s:
                votes += 1.0
            elif self.allow_short and f < s:
                votes -= 1.0
        return votes / float(len(EMA_PAIRS))

    def on_bars(self, ctx, bars):
        self._bar_count += 1
        if self._bar_count < max(200, self.vol_window + 2):
            return
        if (self._bar_count - 1) % self.rebalance_every != 0:
            return

        active_syms: list[str] = []
        raw_signals: list[float] = []
        ret_cols: list[np.ndarray] = []

        for sym in ctx.instruments:
            if sym not in bars:
                continue
            score = self._trend_score(ctx, sym)
            if score is None:
                continue
            closes = ctx.history.closes(sym, self.vol_window + 1)
            if closes is None or len(closes) < self.vol_window + 1:
                continue
            arr = np.asarray(closes, dtype=np.float64)
            if not np.isfinite(arr).all() or np.any(arr <= 0.0):
                continue
            rets = np.diff(arr) / arr[:-1]
            if not np.isfinite(rets).all():
                continue
            active_syms.append(sym)
            raw_signals.append(score)
            ret_cols.append(rets)

        if not active_syms:
            return

        ret_mat = np.column_stack(ret_cols)
        asset_vols = np.std(ret_mat, axis=0, ddof=1) * math.sqrt(252.0)
        sig_vec = np.asarray(raw_signals, dtype=np.float64)

        raw_w = np.zeros(len(active_syms), dtype=np.float64)
        for i, vol in enumerate(asset_vols):
            if math.isfinite(float(vol)) and vol > 1e-6 and abs(sig_vec[i]) > 0.0:
                raw_w[i] = sig_vec[i] / float(vol)

        gross = float(np.sum(np.abs(raw_w)))
        if gross <= 1e-12:
            targets = {sym: 0.0 for sym in bars if ctx.portfolio.position_qty(sym) != 0.0}
            if targets:
                ctx.broker.rebalance_weights(targets, tag="cta_flat", close_missing=True)
            ctx.plot("Portfolio_ExAnte_Vol_Pct", 0.0, pane="own")
            ctx.plot("Gross_Exposure", 0.0, pane="own")
            return

        # Normalize to unit gross first, then apply per-asset cap.
        w = raw_w / gross
        w = np.clip(w, -self.max_asset_weight, self.max_asset_weight)

        # Compute ex-ante annualized portfolio volatility via full sample covariance.
        cov_ann = np.cov(ret_mat, rowvar=False, ddof=1) * 252.0
        cov_mat = np.atleast_2d(cov_ann)
        port_var = float(w @ cov_mat @ w)
        port_vol = math.sqrt(max(port_var, 0.0))

        if port_vol > 1e-6:
            scale = self.target_vol / port_vol
            w = w * scale

        # Respect overall gross exposure cap and per-asset cap.
        w = np.clip(w, -self.max_asset_weight, self.max_asset_weight)
        eff_gross = float(np.sum(np.abs(w)))
        gross_cap = min(self.max_gross, ctx.max_position)
        if eff_gross > gross_cap and eff_gross > 0.0:
            w = w * (gross_cap / eff_gross)

        final_vol = math.sqrt(max(float(w @ cov_mat @ w), 0.0))
        final_gross = float(np.sum(np.abs(w)))
        ctx.plot("Portfolio_ExAnte_Vol_Pct", final_vol * 100.0, pane="own")
        ctx.plot("Gross_Exposure", final_gross, pane="own")
        ctx.stat("last_exante_vol_pct", final_vol * 100.0)
        ctx.stat("last_gross_exposure", final_gross)

        targets = {sym: float(w[i]) for i, sym in enumerate(active_syms)}
        ctx.broker.rebalance_weights(targets, tag="cta_vol_target", close_missing=True)
