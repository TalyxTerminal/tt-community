"""A-Share Point-in-Time Quality-Value Monthly Rotation Strategy.

Selects top N liquid China A-share blue chips once per calendar month using
strictly causal `ctx.fundamentals` (`roe_ttm` and `pe_ttm`):
- Filters to profitable companies with `roe_ttm >= min_roe` and `0 < pe_ttm <= max_pe`.
- Ranks eligible stocks cross-sectionally on ROE (quality) and 1 / PE (value).
- Allocates equally across the top N names while honoring CN A-share long-only,
  T+1 sellable quantity, board-lot, and price-limit rules.
"""
from __future__ import annotations

import math

import talyx_quant as q

TOP_N = q.param("top_n", 5, min=2, max=15, step=1, label="Top N holdings")
MIN_ROE = q.param("min_roe", 0.10, min=0.0, max=0.40, step=0.02, label="Min ROE (decimal)")
MAX_PE = q.param("max_pe", 50.0, min=5.0, max=150.0, step=5.0, label="Max P/E (TTM)")
INVEST = q.param("invest", 0.95, min=0.20, max=1.00, step=0.05, label="Total invested weight")


def _percentile_ranks(pairs: list[tuple[str, float]]) -> dict[str, float]:
    """Return [0, 1] ascending percentile ranks with deterministic tie-breaking."""
    if not pairs:
        return {}
    if len(pairs) == 1:
        return {pairs[0][0]: 1.0}
    ordered = sorted(pairs, key=lambda item: (item[1], item[0]))
    denom = float(len(ordered) - 1)
    return {sym: idx / denom for idx, (sym, _) in enumerate(ordered)}


class AsharePitQualityValue(q.Strategy):
    def on_start(self, ctx):
        self.top_n = int(ctx.params.get("top_n", TOP_N))
        self.min_roe = float(ctx.params.get("min_roe", MIN_ROE))
        self.max_pe = float(ctx.params.get("max_pe", MAX_PE))
        self.invest = float(ctx.params.get("invest", INVEST))
        self._last_month = None

    def on_bars(self, ctx, bars):
        if not bars:
            return
        day = q.trading_day(ctx.now_ns, timezone="Asia/Shanghai")
        month_key = q.rebalance_period_key(day, "month")
        if month_key == self._last_month:
            return

        roe_pairs: list[tuple[str, float]] = []
        ey_pairs: list[tuple[str, float]] = []
        metrics_by_sym: dict[str, tuple[float, float]] = {}

        for sym in ctx.instruments:
            if sym not in bars:
                continue
            roe = ctx.fundamentals.get(sym, "roe_ttm")
            pe = ctx.fundamentals.get(sym, "pe_ttm")
            if not (math.isfinite(roe) and math.isfinite(pe)):
                continue
            if roe < self.min_roe or pe <= 0.0 or pe > self.max_pe:
                continue
            roe_pairs.append((sym, roe))
            ey_pairs.append((sym, 1.0 / pe))
            metrics_by_sym[sym] = (roe, pe)

        if not metrics_by_sym:
            return

        self._last_month = month_key
        roe_ranks = _percentile_ranks(roe_pairs)
        ey_ranks = _percentile_ranks(ey_pairs)

        scored = [
            (0.5 * roe_ranks[sym] + 0.5 * ey_ranks[sym], sym)
            for sym in metrics_by_sym
        ]
        scored.sort(key=lambda item: (-item[0], item[1]))
        chosen = [sym for _, sym in scored[: min(self.top_n, len(scored))]]
        chosen_set = set(chosen)
        weight = self.invest / float(len(chosen))

        targets: dict[str, float] = {}
        for sym in bars:
            pos_qty = ctx.portfolio.position_qty(sym)
            if sym in chosen_set:
                targets[sym] = weight
            elif pos_qty > 0.0 and ctx.portfolio.sellable_qty(sym) > 0.0:
                targets[sym] = 0.0

        if targets:
            ctx.broker.rebalance_weights(targets, tag="ashare_qv_monthly", close_missing=False)

        avg_roe = sum(metrics_by_sym[s][0] for s in chosen) / float(len(chosen))
        avg_pe = sum(metrics_by_sym[s][1] for s in chosen) / float(len(chosen))
        ctx.plot("Portfolio_Avg_ROE_Pct", avg_roe * 100.0, pane="own")
        ctx.plot("Portfolio_Avg_PE", avg_pe, pane="own")
        ctx.stat("eligible_count", float(len(metrics_by_sym)))
        ctx.stat("last_avg_roe_pct", avg_roe * 100.0)
        ctx.stat("last_avg_pe", avg_pe)
        ctx.log(
            f"Monthly rebalance ({day}): {', '.join(chosen)} | avg ROE={avg_roe:.1%}, avg PE={avg_pe:.1f}",
        )
