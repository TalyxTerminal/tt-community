"""Perpetual Trend with Funding Crowding Filter.

Trades 4-hour EMA trend direction on a linear USDT perpetual contract while
monitoring real causal 8-hour funding rates via `ctx.funding_rate(sym)`:
- Uncrowded trend: holds full `base_weight`.
- Elevated adverse funding (>= caution_funding_bps): scales target exposure to 70%.
- Extreme adverse funding (>= extreme_funding_bps): blocks new entries in the crowded
  direction and trims any existing position down to `base_weight * crowded_scale`.
"""
from __future__ import annotations

import math

import talyx_quant as q

FAST_EMA = q.param("fast_ema", 24, min=6, max=120, step=6, label="Fast EMA (bars)")
SLOW_EMA = q.param("slow_ema", 96, min=24, max=360, step=12, label="Slow EMA (bars)")
BASE_WEIGHT = q.param("base_weight", 0.80, min=0.10, max=2.00, step=0.10, label="Base target weight")
CAUTION_FUNDING_BPS = q.param("caution_funding_bps", 2.0, min=0.5, max=20.0, step=0.5, label="Caution funding (bps / 8h)")
EXTREME_FUNDING_BPS = q.param("extreme_funding_bps", 5.0, min=1.0, max=40.0, step=0.5, label="Extreme funding (bps / 8h)")
CROWDED_SCALE = q.param("crowded_scale", 0.40, min=0.0, max=0.90, step=0.05, label="Crowded position scale")
ALLOW_SHORT = q.param("allow_short", True, label="Trade short trend")

REBALANCE_DEADBAND = 0.08


class PerpFundingTrendFilter(q.Strategy):
    def on_start(self, ctx):
        self.fast_ema = int(ctx.params.get("fast_ema", FAST_EMA))
        self.slow_ema = int(ctx.params.get("slow_ema", SLOW_EMA))
        self.base_weight = float(ctx.params.get("base_weight", BASE_WEIGHT))
        self.caution_bps = float(ctx.params.get("caution_funding_bps", CAUTION_FUNDING_BPS))
        self.extreme_bps = float(ctx.params.get("extreme_funding_bps", EXTREME_FUNDING_BPS))
        self.crowded_scale = float(ctx.params.get("crowded_scale", CROWDED_SCALE))
        self.allow_short = bool(ctx.params.get("allow_short", ALLOW_SHORT))

        if self.fast_ema >= self.slow_ema:
            raise ValueError("fast_ema must be strictly less than slow_ema.")
        if self.caution_bps > self.extreme_bps:
            raise ValueError("caution_funding_bps must be less than or equal to extreme_funding_bps.")

        ctx.indicators.ema("ema_fast", self.fast_ema)
        ctx.indicators.ema("ema_slow", self.slow_ema)
        self._last_target: dict[str, float] = {}

    def on_bars(self, ctx, bars):
        for sym, bar in bars.items():
            fast = ctx.indicator("ema_fast", sym)
            slow = ctx.indicator("ema_slow", sym)
            funding = ctx.funding_rate(sym)
            funding_bps = funding * 10_000.0 if (funding is not None and math.isfinite(funding)) else 0.0

            if math.isfinite(fast):
                ctx.plot("EMA_Fast", fast, pane="price", instrument=sym)
            if math.isfinite(slow):
                ctx.plot("EMA_Slow", slow, pane="price", instrument=sym)
            ctx.plot("Funding_8h_bps", funding_bps, pane="own", instrument=sym)

            if not (math.isfinite(fast) and math.isfinite(slow)):
                continue

            pos_qty = ctx.portfolio.position_qty(sym)
            equity = ctx.portfolio.equity
            cur_weight = (
                (pos_qty * bar.close * ctx.contract_multiplier(sym)) / equity
                if equity > 0.0
                else 0.0
            )

            desired = 0.0
            if fast > slow and bar.close > slow:
                # Uptrend: positive funding means longs pay shorts (adverse for longs).
                adverse_bps = funding_bps
                if adverse_bps >= self.extreme_bps:
                    desired = self.base_weight * self.crowded_scale if pos_qty > 0.0 else 0.0
                elif adverse_bps >= self.caution_bps:
                    desired = self.base_weight * 0.70
                else:
                    desired = self.base_weight
            elif self.allow_short and fast < slow and bar.close < slow:
                # Downtrend: negative funding means shorts pay longs (adverse for shorts).
                adverse_bps = -funding_bps
                if adverse_bps >= self.extreme_bps:
                    desired = -self.base_weight * self.crowded_scale if pos_qty < 0.0 else 0.0
                elif adverse_bps >= self.caution_bps:
                    desired = -self.base_weight * 0.70
                else:
                    desired = -self.base_weight

            cap = min(ctx.max_position, self.base_weight)
            desired = max(-cap, min(cap, desired))
            ctx.plot("Target_Exposure", desired, pane="own", instrument=sym)

            if desired == 0.0:
                if pos_qty != 0.0:
                    ctx.broker.close(sym, reason="trend_or_funding_exit")
                self._last_target[sym] = 0.0
                continue

            if abs(desired - cur_weight) >= REBALANCE_DEADBAND or (desired * pos_qty <= 0.0):
                tag = "entry:perp_trend" if pos_qty == 0.0 else "rebalance:funding_throttle"
                ctx.broker.target_weight(sym, desired, tag=tag)
                self._last_target[sym] = desired
                ctx.stat("last_funding_8h_bps", funding_bps)
                ctx.stat("last_target_exposure", desired)
