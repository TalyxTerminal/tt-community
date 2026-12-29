"""Turtle Donchian ATR Breakout Strategy.

Single-asset long-only breakout model:
- Entry: close breaks above the prior bar's N-day Donchian high.
- Sizing: inverse-ATR risk sizing via `q.risk_size(...)` capped at `max_weight`.
- Risk Control: exchange-hosted ATR trailing stop attached via `ctx.broker.bracket(..., trail_offset=...)`.
- Exit: close breaks below the prior bar's M-day Donchian low (or trailing stop triggers intrabar).
"""
from __future__ import annotations

import math

import talyx_quant as q

ENTRY_WINDOW = q.param("entry_window", 20, min=5, max=120, step=5, label="Entry Donchian window")
EXIT_WINDOW = q.param("exit_window", 10, min=3, max=60, step=1, label="Exit Donchian window")
ATR_WINDOW = q.param("atr_window", 20, min=5, max=60, step=1, label="ATR window")
RISK_PCT = q.param("risk_pct", 1.5, min=0.25, max=5.0, step=0.25, label="Risk per trade (%)")
STOP_ATR = q.param("stop_atr", 2.0, min=0.5, max=6.0, step=0.5, label="Trailing stop (ATR)")
MAX_WEIGHT = q.param("max_weight", 0.95, min=0.10, max=1.00, step=0.05, label="Max position weight")


class TurtleAtrBreakout(q.Strategy):
    def on_start(self, ctx):
        self.entry_window = int(ctx.params.get("entry_window", ENTRY_WINDOW))
        self.exit_window = int(ctx.params.get("exit_window", EXIT_WINDOW))
        self.atr_window = int(ctx.params.get("atr_window", ATR_WINDOW))
        self.risk_pct = float(ctx.params.get("risk_pct", RISK_PCT))
        self.stop_atr = float(ctx.params.get("stop_atr", STOP_ATR))
        self.max_weight = float(ctx.params.get("max_weight", MAX_WEIGHT))
        if self.exit_window >= self.entry_window:
            raise ValueError("exit_window must be strictly less than entry_window.")

        ctx.indicators.donchian_high("ch_hi", self.entry_window)
        ctx.indicators.donchian_low("ch_lo", self.exit_window)
        ctx.indicators.atr("atr", self.atr_window)
        self._prev_hi: dict[str, float] = {}
        self._prev_lo: dict[str, float] = {}

    def on_bars(self, ctx, bars):
        for sym, bar in bars.items():
            hi = ctx.indicator("ch_hi", sym)
            lo = ctx.indicator("ch_lo", sym)
            atr = ctx.indicator("atr", sym)

            prev_hi = self._prev_hi.get(sym)
            prev_lo = self._prev_lo.get(sym)
            self._prev_hi[sym] = hi
            self._prev_lo[sym] = lo

            if prev_hi is not None and math.isfinite(prev_hi):
                ctx.plot("Donchian_High", prev_hi, pane="price", instrument=sym)
            if prev_lo is not None and math.isfinite(prev_lo):
                ctx.plot("Donchian_Low", prev_lo, pane="price", instrument=sym)
            if math.isfinite(atr):
                ctx.plot("ATR", atr, pane="own", instrument=sym)

            if (
                prev_hi is None
                or prev_lo is None
                or not (math.isfinite(prev_hi) and math.isfinite(prev_lo) and math.isfinite(atr) and atr > 0.0)
            ):
                continue

            qty = ctx.portfolio.position_qty(sym)
            if qty <= 0.0 and not ctx.broker.open_orders(sym):
                if bar.close > prev_hi:
                    stop_dist = self.stop_atr * atr
                    cap = min(ctx.max_position, self.max_weight)
                    size = q.risk_size(
                        self.risk_pct,
                        ctx.portfolio.equity,
                        stop_dist,
                        bar.close,
                        cap,
                        multiplier=ctx.contract_multiplier(sym),
                    )
                    if size > 0.0:
                        ctx.broker.bracket(
                            sym,
                            "buy",
                            size,
                            trail_offset=stop_dist,
                            tag="entry:turtle_breakout",
                        )
            elif qty > 0.0 and bar.close < prev_lo:
                ctx.broker.cancel_all(sym)
                ctx.broker.close(sym, reason="exit:donchian_low")
