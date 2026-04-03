from __future__ import annotations

import pandas as pd


def get_session(ts: pd.Timestamp) -> str:
    hour = ts.hour
    if 0 <= hour < 8:
        return "asia"
    elif 8 <= hour < 13:
        return "london"
    elif 13 <= hour < 16:
        return "london_newyork_overlap"
    elif 16 <= hour < 22:
        return "newyork"
    else:
        return "rollover"


def add_session_column(df: pd.DataFrame, ts_col: str = "tsevent") -> pd.Series:
    ts = pd.to_datetime(df[ts_col])
    return ts.apply(get_session).rename("session")
