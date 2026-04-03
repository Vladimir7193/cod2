from __future__ import annotations

import pandas as pd
import numpy as np


def htf_trend_state(df_1h: pd.DataFrame, fast_span: int = 20, slow_span: int = 50) -> pd.Series:
    """
    Простейший HTF-bias по EMA(20)/EMA(50):
    > 0 → бычий, < 0 → медвежий, 0 → флэт.
    """
    df = df_1h.copy()
    if "close" not in df.columns:
        raise ValueError("df_1h must have 'close' column")

    ema_fast = df["close"].ewm(span=fast_span).mean()
    ema_slow = df["close"].ewm(span=slow_span).mean()
    bias = ema_fast - ema_slow

    # нормализуем знак: >0 bull, <0 bear, ~0 flat
    out = pd.Series(0.0, index=df.index)
    out[bias > 0] = 1.0
    out[bias < 0] = -1.0
    return out.rename("htfbias")


def merge_htf_to_base(df_1m: pd.DataFrame, df_1h_with_bias: pd.DataFrame, col: str = "htfbias") -> pd.Series:
    """
    Мержим HTF-bias с 1h на 1m без look-ahead:
    каждому 1m бару даём значение последнего закрытого 1h бара.
    """
    df1m = df_1m.copy()
    if "ts" in df1m.columns:
        ts_1m = pd.to_datetime(df1m["ts"])
    else:
        ts_1m = pd.to_datetime(df1m.index)

    df1h = df_1h_with_bias.copy()
    ts_1h = pd.to_datetime(df1h.index)

    # reindex по 1m с помощью forward-fill
    htf_series = df1h[col]
    htf_series.index = ts_1h

    merged = htf_series.reindex(ts_1m, method="ffill")
    return merged.rename(col)


def vwap_session(df_1m: pd.DataFrame) -> pd.Series:
    """
    Простейший session VWAP (по всем барам).
    """
    df = df_1m.copy()
    if "ts" in df.columns:
        df.index = pd.to_datetime(df["ts"])
    price = df["close"]
    vol = df["volume"]
    cum_pv = (price * vol).cumsum()
    cum_vol = vol.cumsum().replace(0, np.nan)
    vwap = cum_pv / cum_vol
    return vwap.rename("vwap")
