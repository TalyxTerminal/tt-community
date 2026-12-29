"""Connors RSI(2) Trend Pullback Strategy.

Long-only single-asset mean-reversion timing within a primary uptrend:
- Entry: close > SMA(trend_window) and RSI(rsi_window) < rsi_entry.
- Exit: close > SMA(exit_window) (respects T+1 sellable_qty on CN A-shares).
- Plots SMA(200), SMA(5), and RSI(2) for Chart research layer inspection.
"""
from __future__ import annotations

import math

import talyx_quant as q

TREND_WINDOW = q.param("trend_window", 200, min=50, max=400, step=10, label="Trend SMA window")
EXIT_WINDOW = q.param("exit_window", 5, min=2, max=30, step=1, label="Exit SMA window")
RSI_WINDOW = q.param("rsi_window", 2, min=2, max=14, step=1, label="RSI period")
RSI_ENTRY = q.param("rsi_entry", 10.0, min=1.0, max=35.0, step=1.0, label="RSI oversold entry")
INVEST = q.param("invest", 0.95, min=0.10, max=1.00, step=0.05, label="Target weight")


class ConnorsRsi2Pullback(q.Strategy):
    def on_start(self, ctx):
        self.trend_window = int(ctx.params.get("trend_window", TREND_WINDOW))
        self.exit_window = int(ctx.params.get("exit_window", EXIT_WINDOW))
        self.rsi_window = int(ctx.params.get("rsi_window", RSI_WINDOW))
        self.rsi_entry = float(ctx.params.get("rsi_entry", RSI_ENTRY))
        self.invest = float(ctx.params.get("invest", INVEST))
        if self.exit_window >= self.trend_window:
            raise ValueError("exit_window must be strictly less than trend_window.")
        ctx.indicators.sma("trend_sma", self.trend_window)
        ctx.indicators.sma("exit_sma", self.exit_window)
        ctx.indicators.rsi("rsi", self.rsi_window)
        self._entries = 0
        self._exits = 0

    def on_bars(self, ctx, bars):
        for sym, bar in bars.items():
            trend_val = ctx.indicator("trend_sma", sym)
            exit_val = ctx.indicator("exit_sma", sym)
            rsi_val = ctx.indicator("rsi", sym)

            if math.isfinite(trend_val):
                ctx.plot("SMA_Trend", trend_val, pane="price", instrument=sym)
            if math.isfinite(exit_val):
                ctx.plot("SMA_Exit", exit_val, pane="price", instrument=sym)
            if math.isfinite(rsi_val):
                ctx.plot("RSI_2", rsi_val, pane="own", instrument=sym)

            if not (math.isfinite(trend_val) and math.isfinite(exit_val) and math.isfinite(rsi_val)):
                continue

            qty = ctx.portfolio.position_qty(sym)
            if qty <= 0.0:
                if bar.close > trend_val and rsi_val < self.rsi_entry:
                    ctx.broker.target_weight(sym, self.invest, tag="entry:rsi2_pullback")
                    self._entries += 1
                    ctx.stat("entry_signals", float(self._entries))
            else:
                if bar.close > exit_val and ctx.portfolio.sellable_qty(sym) > 0.0:
                    ctx.broker.close(sym, reason="exit:reclaim_sma5")
                    self._exits += 1
                    ctx.stat("exit_signals", float(self._exits))
