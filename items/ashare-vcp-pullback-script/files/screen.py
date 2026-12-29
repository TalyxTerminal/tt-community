SCREEN = {
    "lookback_days": 150,
    "fields": ["open", "high", "low", "close", "volume"],
    "adjusted": True,
}

# Tunable thresholds
MIN_BARS = 120
VOL_CONTRACTION_MAX = 0.75
RANGE_CONTRACTION_MAX = 0.80
VOL3_TO_VOL20_MAX = 0.75
SMA20_LOWER_MULT = 0.97
SMA20_UPPER_MULT = 1.04


def screen(m):
    """Find A-shares with bullish medium-term MAs, 10D/30D VCP contraction, and 3D low-volume pullback to SMA20."""
    out = []
    for s in m.instruments:
        if getattr(s, "st", False) or getattr(s, "halted", False):
            continue

        c = s.close
        h = s.high
        lo = s.low
        v = s.volume
        if len(c) < MIN_BARS:
            continue

        c_win = c[-MIN_BARS:]
        h_win = h[-40:]
        lo_win = lo[-40:]
        v_win = v[-20:]
        if not (
            np.all(np.isfinite(c_win))
            and np.all(np.isfinite(h_win))
            and np.all(np.isfinite(lo_win))
            and np.all(np.isfinite(v_win))
        ):
            continue
        if c_win[-1] <= 0.0:
            continue

        # 1. Medium-term bullish MA stack: SMA20 > SMA60 > SMA120, with SMA60 rising over last 10 bars
        sma20 = float(np.mean(c[-20:]))
        sma60 = float(np.mean(c[-60:]))
        sma120 = float(np.mean(c[-120:]))
        sma60_prev = float(np.mean(c[-70:-10]))
        if not (sma20 > sma60 > sma120 and sma60 > sma60_prev and c[-1] >= sma60):
            continue

        # 2. Volatility contraction: recent 10-day return std & range narrower than prior 30-day window
        rets = (c[-41:][1:] / c[-41:][:-1]) - 1.0
        if not np.all(np.isfinite(rets)):
            continue
        recent_vol = float(np.std(rets[-10:]))
        prior_vol = float(np.std(rets[-40:-10]))
        if prior_vol <= 0.0:
            continue
        vol_contraction = recent_vol / prior_vol
        if vol_contraction >= VOL_CONTRACTION_MAX:
            continue

        prior_mid = float(np.mean(c[-40:-10]))
        if prior_mid <= 0.0 or sma20 <= 0.0:
            continue
        recent_range = (float(np.max(h[-10:])) - float(np.min(lo[-10:]))) / sma20
        prior_range = (float(np.max(h[-40:-10])) - float(np.min(lo[-40:-10]))) / prior_mid
        if prior_range <= 0.0 or (recent_range / prior_range) >= RANGE_CONTRACTION_MAX:
            continue

        # 3. Recent 3-day volume contraction + controlled pullback toward SMA20
        vol20 = float(np.mean(v[-20:]))
        vol3 = float(np.mean(v[-3:]))
        vol_mid = float(np.mean(v[-10:-3]))
        if vol20 <= 0.0 or vol_mid <= 0.0:
            continue
        vol_ratio_3d = vol3 / vol20
        if not (vol_ratio_3d < VOL3_TO_VOL20_MAX and vol3 < vol_mid and v[-1] < vol20):
            continue

        last_close = float(c[-1])
        recent_high_10 = float(np.max(h[-10:]))
        if not (SMA20_LOWER_MULT * sma20 <= last_close <= SMA20_UPPER_MULT * sma20 and last_close < recent_high_10):
            continue

        out.append({
            "instrumentId": s.instrumentId,
            "columns": {
                "vol_contraction": round(vol_contraction, 3),
                "vol_ratio_3d": round(vol_ratio_3d, 3),
                "dist_sma20_pct": round((last_close / sma20 - 1.0) * 100.0, 2),
            },
        })
    return out
