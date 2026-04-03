from __future__ import annotations

from typing import List
import pandas as pd
import numpy as np

from scanner.events.eventframe import SweepEvent


def label_outcomes(
    df: pd.DataFrame,
    events: List[SweepEvent],
    horizons: List[int] | None = None,
    sl_buffer_bps: float = 5,
    tp_r_multiple: float = 2.0,
    fee_rate: float = 0.0006,
    slippage_bps: float = 2.0,
) -> pd.DataFrame:
    if horizons is None:
        horizons = [5, 10, 20]

    work = df.copy()
    if "ts" not in work.columns:
        work = work.reset_index().rename(columns={"index": "ts"})

    records = []
    fee_bps = fee_rate * 2 * 10000

    for ev in events:
        idx = ev.barindex
        entry = float(work.iloc[idx]["close"])

        if ev.side == "long":
            sl = ev.sweepextreme * (1 - sl_buffer_bps / 10000)
            risk = entry - sl
            tp = entry + risk * tp_r_multiple
        else:
            sl = ev.sweepextreme * (1 + sl_buffer_bps / 10000)
            risk = sl - entry
            tp = entry - risk * tp_r_multiple

        future = work.iloc[idx + 1 : idx + 1 + max(horizons)]
        if future.empty:
            continue

        if ev.side == "long":
            mfe = (future["high"].max() - entry) / entry * 10000
            mae = (entry - future["low"].min()) / entry * 10000
        else:
            mfe = (entry - future["low"].min()) / entry * 10000
            mae = (future["high"].max() - entry) / entry * 10000

        tphit = False
        slhit = False
        tpbar = None
        slbar = None

        for j, (_, fbar) in enumerate(future.iterrows(), start=1):
            if ev.side == "long":
                if not tphit and fbar["high"] >= tp:
                    tphit = True
                    tpbar = j
                if not slhit and fbar["low"] <= sl:
                    slhit = True
                    slbar = j
            else:
                if not tphit and fbar["low"] <= tp:
                    tphit = True
                    tpbar = j
                if not slhit and fbar["high"] >= sl:
                    slhit = True
                    slbar = j

        if tphit and (not slhit or tpbar < slbar):
            outcome = "tpfirst"
            outcome_ret_bps = (abs(risk) / entry * 10000) * tp_r_multiple
        elif slhit:
            outcome = "slfirst"
            outcome_ret_bps = -(abs(risk) / entry * 10000)
        else:
            outcome = "notouch"
            last_close = future.iloc[-1]["close"]
            raw_ret = (last_close - entry) / entry * 10000
            outcome_ret_bps = raw_ret if ev.side == "long" else -raw_ret

        row = ev.to_dict()
        row["entryprice"] = round(entry, 2)
        row["slprice"] = round(sl, 2)
        row["tpprice"] = round(tp, 2)
        row["riskbps"] = round(abs(entry - sl) / entry * 10000, 2)
        row["mfebps"] = round(float(mfe), 2)
        row["maebps"] = round(float(mae), 2)
        row["outcome"] = outcome
        row["outcomeretbps"] = round(float(outcome_ret_bps - fee_bps - slippage_bps), 2)
        row["tpbar"] = tpbar
        row["slbar"] = slbar

        for h in horizons:
            if idx + h < len(work):
                future_close = float(work.iloc[idx + h]["close"])
                ret = (future_close - entry) / entry * 10000
                if ev.side == "short":
                    ret = -ret
                row[f"ret{h}bbps"] = round(float(ret - fee_bps - slippage_bps), 2)
            else:
                row[f"ret{h}bbps"] = np.nan

        records.append(row)

    return pd.DataFrame(records)
