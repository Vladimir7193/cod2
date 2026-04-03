from __future__ import annotations

import numpy as np
import pandas as pd


def compute_edge_metrics(df: pd.DataFrame, retcol: str = "ret10bbps") -> dict:
    sub = df.dropna(subset=[retcol]).copy()
    if sub.empty:
        return {"error": "no data"}

    rets = sub[retcol].astype(float)
    winners = rets[rets > 0]
    losers = rets[rets <= 0]

    hitrate = len(winners) / len(rets) if len(rets) else 0.0
    avgwin = float(winners.mean()) if len(winners) else 0.0
    avgloss = float(losers.mean()) if len(losers) else 0.0
    expectancy = hitrate * avgwin + (1 - hitrate) * avgloss

    metrics = {
        "nevents": int(len(rets)),
        "hitrate": round(hitrate, 4),
        "avgwinnerbps": round(avgwin, 2),
        "avgloserbps": round(avgloss, 2),
        "payoffratio": round(abs(avgwin / avgloss), 3) if avgloss != 0 else np.nan,
        "expectancybps": round(expectancy, 2),
        "totalretbps": round(float(rets.sum()), 2),
        "sharpeproxy": round(float(rets.mean() / rets.std()), 3) if rets.std() != 0 else np.nan,
    }

    if "mfebps" in sub.columns:
        metrics["avgmfebps"] = round(float(sub["mfebps"].mean()), 2)
    if "maebps" in sub.columns:
        metrics["avgmaebps"] = round(float(sub["maebps"].mean()), 2)

    return metrics


def print_edge_report(metrics: dict, title: str = "EDGE REPORT") -> None:
    print("=" * 56)
    print(title)
    print("=" * 56)
    for k, v in metrics.items():
        print(f"{k:28} {v}")
    print("=" * 56)
