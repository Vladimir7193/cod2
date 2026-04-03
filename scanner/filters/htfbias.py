import pandas as pd
from scanner.features.context import htf_trend_state, merge_htf_to_base, vwap_session


def addhtfcontext(df_1m: pd.DataFrame, df_1h: pd.DataFrame) -> pd.DataFrame:
    df_1m = df_1m.copy()

    bias = htf_trend_state(df_1h)
    df_1h_with_bias = df_1h.copy()
    df_1h_with_bias["htfbias"] = bias

    df_1m["htfbias"] = merge_htf_to_base(
        df_1m,
        df_1h_with_bias,
        col="htfbias",
    )

    df_1m["vwap"] = vwap_session(df_1m).values
    return df_1m


def iswithhtfbias(event_side: str, htfbias: float) -> bool:
    if htfbias == 0.0:
        return True
    if event_side == "long" and htfbias > 0:
        return True
    if event_side == "short" and htfbias < 0:
        return True
    return False