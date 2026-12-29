"""Global Equities Dual Momentum (GEM) — Multi-File Strategy Entry Point.

Evaluates 12-month trailing total returns once per calendar month using helper
functions imported from `momentum.py`:
1. Relative momentum: compare US equities (`US:SPY`) vs Ex-US equities (`US:VEU`).
2. Absolute momentum: compare the equity winner against short-term Treasuries (`US:SHY`).
3. If equities beat `US:SHY`, hold the stronger equity ETF; otherwise rotate into `US:AGG`.
"""
from __future__ import annotations

import talyx_quant as q

from momentum import LOOKBACK_BARS, TARGET_WEIGHT, select_gem_target, trailing_return

US_EQUITY = "US:SPY"
INTL_EQUITY = "US:VEU"
CASH_PROXY = "US:SHY"
DEFENSIVE_BOND = "US:AGG"


def _canonical_ticker(sym: str) -> str:
    text = str(sym).strip()
    if ":" in text:
        text = text.rsplit(":", 1)[-1]
    if "@" in text:
        text = text.split("@", 1)[0]
    if "." in text:
        text = text.split(".", 1)[0]
    return text.upper()


def _resolve_symbol(instruments, fallback: str) -> str:
    want = _canonical_ticker(fallback)
    for inst in instruments:
        if _canonical_ticker(inst) == want:
            return inst
    return fallback


class DualMomentumGEM(q.Strategy):
    def on_start(self, ctx):
        self.lookback = int(ctx.params.get("lookback_bars", LOOKBACK_BARS))
        self.target_weight = float(ctx.params.get("target_weight", TARGET_WEIGHT))
        self.us_equity = _resolve_symbol(ctx.instruments, US_EQUITY)
        self.intl_equity = _resolve_symbol(ctx.instruments, INTL_EQUITY)
        self.cash_proxy = _resolve_symbol(ctx.instruments, CASH_PROXY)
        self.defensive_bond = _resolve_symbol(ctx.instruments, DEFENSIVE_BOND)
        self._last_month = None
        self._active_target = None

    def on_bars(self, ctx, bars):
        required = (self.us_equity, self.intl_equity, self.cash_proxy, self.defensive_bond)
        if not all(sym in bars for sym in required):
            return

        day = q.trading_day(ctx.now_ns, timezone="America/New_York")
        month_key = q.rebalance_period_key(day, "month")
        if month_key == self._last_month:
            return

        returns_map: dict[str, float] = {}
        for sym in (self.us_equity, self.intl_equity, self.cash_proxy):
            closes = ctx.history.closes(sym, self.lookback + 1)
            ret = trailing_return(closes, self.lookback)
            if ret is None:
                return
            returns_map[sym] = ret

        self._last_month = month_key
        ctx.plot("SPY_12M_Ret_Pct", returns_map[self.us_equity] * 100.0, pane="own", instrument=self.us_equity)
        ctx.plot("VEU_12M_Ret_Pct", returns_map[self.intl_equity] * 100.0, pane="own", instrument=self.us_equity)
        ctx.plot("SHY_12M_Ret_Pct", returns_map[self.cash_proxy] * 100.0, pane="own", instrument=self.us_equity)

        winner, regime = select_gem_target(
            returns_map,
            us_equity=self.us_equity,
            intl_equity=self.intl_equity,
            cash_proxy=self.cash_proxy,
            defensive_bond=self.defensive_bond,
        )

        if winner != self._active_target:
            ctx.log(
                f"GEM switch -> {winner} ({regime}) | "
                f"SPY={returns_map[self.us_equity]:.2%}, VEU={returns_map[self.intl_equity]:.2%}, SHY={returns_map[self.cash_proxy]:.2%}",
                instrument=winner,
            )
            self._active_target = winner

        targets = {sym: (self.target_weight if sym == winner else 0.0) for sym in required}
        ctx.broker.rebalance_weights(targets, tag="gem_monthly", close_missing=True)
        ctx.stat("last_spy_12m_ret", returns_map[self.us_equity])
        ctx.stat("last_veu_12m_ret", returns_map[self.intl_equity])
