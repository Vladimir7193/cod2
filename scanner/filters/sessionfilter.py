import pandas as pd


def getsession(dt) -> str:
    hour = pd.to_datetime(dt).hour
    if 0 <= hour < 8:
        return "asia"
    elif 8 <= hour < 16:
        return "london"
    else:
        return "newyork"


def addsession(df: pd.DataFrame) -> pd.Series:
    if "ts" in df.columns:
        ts = pd.to_datetime(df["ts"])
    else:
        ts = pd.to_datetime(df.index)

    session = ts.map(getsession)
    return session.rename("session")