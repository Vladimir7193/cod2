from __future__ import annotations

from typing import List
import pandas as pd
import numpy as np

from scanner.events.eventframe import SweepEvent
from scanner.features.featureframe import (
    rolling_swing_low,
    rolling_swing_high,
    relative_volume,
    compute_atr,
    atr_norm_range,
    lower_wick_body_ratio,
    upper_wick_body_ratio,
    add_daily_open,
)


def _check_reclaim(df: pd.DataFrame, sweepindex: int, reflevel: float, side: str, reclaimbars: int = 3):
    for j in range(1, reclaimbars + 1):
        idx = sweepindex + j
        if idx >= len(df):
            break
        close = df.iloc[idx]["close"]
        if side == "long" and close > reflevel:
            return True, j
        if side == "short" and close < reflevel:
            return True, j
    return False, 0


def detect_sweep_events(
    df: pd.DataFrame,
    symbol: str = "BTCUSDT",
    swinglookback: int = 10,
    sweep_bps_min: float = 5,
    sweep_bps_max: float = 80,
    volume_ratio_threshold: float = 1.2,
    atr_period: int = 10,
    atr_norm_min: float = 1,
    reclaimbars: int = 3,
) -> List[SweepEvent]:
    df = df.copy()

    if "ts" not in df.columns:
        df = df.reset_index().rename(columns={"index": "ts"})

    swing_low = rolling_swing_low(df, swinglookback)
    swing_high = rolling_swing_high(df, swinglookback)
    relvol = relative_volume(df, 20)
    atr = compute_atr(df, atr_period)
    atrn = atr_norm_range(df, atr)
    lwbr = lower_wick_body_ratio(df)
    uwbr = upper_wick_body_ratio(df)
    daily_open = add_daily_open(df)

    events: List[SweepEvent] = []

    for i in range(swinglookback + 1, len(df) - reclaimbars):
        bar = df.iloc[i]
        sl = swing_low.iloc[i]
        sh = swing_high.iloc[i]

        if pd.isna(sl) or pd.isna(sh):
            continue

        rv = relvol.iloc[i]
        an = atrn.iloc[i]
        if pd.isna(rv) or pd.isna(an):
            continue

        if rv < volume_ratio_threshold:
            continue
        if an < atr_norm_min:
            continue

        ts = pd.to_datetime(bar["ts"])
        dopen = daily_open.iloc[i]
        distbps = ((bar["close"] - dopen) / dopen * 10000) if pd.notna(dopen) and dopen != 0 else 0.0

        depthdown = (sl - bar["low"]) / sl * 10000
        if sweep_bps_min <= depthdown <= sweep_bps_max:
            reclaimok, rb = _check_reclaim(df, i, sl, "long", reclaimbars)
            events.append(
                SweepEvent(
                    symbol=symbol,
                    tsevent=ts,
                    eventtype="long_reversal_after_sweep",
                    side="long",
                    reflevel=sl,
                    sweepextreme=bar["low"],
                    sweepdepthbps=depthdown,
                    reclaimconfirmed=reclaimok,
                    reclaimbars=rb,
                    relvolume=rv,
                    atrnorm=an,
                    wickbodyratio=0.0 if pd.isna(lwbr.iloc[i]) else lwbr.iloc[i],
                    dailyopendistbps=distbps,
                    barindex=i,
                )
            )

        depthup = (bar["high"] - sh) / sh * 10000
        if sweep_bps_min <= depthup <= sweep_bps_max:
            reclaimok, rb = _check_reclaim(df, i, sh, "short", reclaimbars)
            events.append(
                SweepEvent(
                    symbol=symbol,
                    tsevent=ts,
                    eventtype="short_reversal_after_sweep",
                    side="short",
                    reflevel=sh,
                    sweepextreme=bar["high"],
                    sweepdepthbps=depthup,
                    reclaimconfirmed=reclaimok,
                    reclaimbars=rb,
                    relvolume=rv,
                    atrnorm=an,
                    wickbodyratio=0.0 if pd.isna(uwbr.iloc[i]) else uwbr.iloc[i],
                    dailyopendistbps=distbps,
                    barindex=i,
                )
            )

    return events
