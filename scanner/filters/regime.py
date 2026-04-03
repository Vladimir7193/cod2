from __future__ import annotations

import numpy as np
import pandas as pd


def classify_regime(df_1h: pd.DataFrame, atr_window: int = 14) -> pd.Series:
    """
    Простая классификация режима на HTF:
    - TRENDUP    : EMA20 > EMA50 * 1.002
    - TRENDDOWN  : EMA20 < EMA50 * 0.998
    - RANGE      : иначе
    """
    df = df_1h.copy()
    ema20 = df["close"].ewm(span=20).mean()
    ema50 = df["close"].ewm(span=50).mean()

    regime = pd.Series("RANGE", index=df.index)
    regime[ema20 > ema50 * 1.002] = "TRENDUP"
    regime[ema20 < ema50 * 0.998] = "TRENDDOWN"

    return regime.rename("regime")


def classify_volatility(df_1h: pd.DataFrame, atr_window: int = 14) -> pd.Series:
    """
    Volatility state по ATR:
    - LOWVOL      : ATR/ATR_MA < 0.7
    - EXPANSION   : > 1.5
    - EXHAUSTION  : > 2.2
    - NORMAL      : иначе
    """
    df = df_1h.copy()
    high = df["high"]
    low = df["low"]
    close = df["close"]

    prev_close = close.shift(1)
    tr = pd.concat(
        [
            high - low,
            (high - prev_close).abs(),
            (low - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)

    atr = tr.ewm(span=atr_window).mean()
    atr_ma = atr.rolling(50).mean()
    ratio = atr / atr_ma.replace(0, np.nan)

    volstate = pd.Series("NORMAL", index=df.index)
    volstate[ratio < 0.7] = "LOWVOL"
    volstate[ratio > 1.5] = "EXPANSION"
    volstate[ratio > 2.2] = "EXHAUSTION"

    return volstate.rename("volstate")
