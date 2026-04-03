from __future__ import annotations

import pandas as pd
import numpy as np


def rolling_swing_low(df: pd.DataFrame, lookback: int = 20) -> pd.Series:
    return df["low"].rolling(lookback).min().shift(1)


def rolling_swing_high(df: pd.DataFrame, lookback: int = 20) -> pd.Series:
    return df["high"].rolling(lookback).max().shift(1)


def relative_volume(df: pd.DataFrame, window: int = 20) -> pd.Series:
    med = df["volume"].rolling(window).median()
    return df["volume"] / med.replace(0, np.nan)


def compute_atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    prev_close = df["close"].shift(1)
    tr = pd.concat(
        [
            df["high"] - df["low"],
            (df["high"] - prev_close).abs(),
            (df["low"] - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return tr.rolling(period).mean()


def atr_norm_range(df: pd.DataFrame, atr: pd.Series) -> pd.Series:
    return ((df["high"] - df["low"]) / atr.replace(0, np.nan)) * 10000


def lower_wick_body_ratio(df: pd.DataFrame) -> pd.Series:
    body_low = np.minimum(df["open"], df["close"])
    lower_wick = body_low - df["low"]
    body = (df["close"] - df["open"]).abs()
    return lower_wick / body.replace(0, np.nan)


def upper_wick_body_ratio(df: pd.DataFrame) -> pd.Series:
    body_high = np.maximum(df["open"], df["close"])
    upper_wick = df["high"] - body_high
    body = (df["close"] - df["open"]).abs()
    return upper_wick / body.replace(0, np.nan)


def add_daily_open(df: pd.DataFrame) -> pd.Series:
    if "ts" in df.columns:
        ts = pd.to_datetime(df["ts"])
    else:
        ts = pd.to_datetime(df.index)
    date_key = ts.dt.date
    dopen = df.groupby(date_key)["open"].transform("first")
    return dopen.rename("daily_open")
