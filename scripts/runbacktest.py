#!/usr/bin/env python3

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd

from scanner.config import RAW_DIR, SILVER_DIR, load_app_config
from scanner.data.loaders import load_parquet
from scanner.events.statemachine import detectsweepevents
from scanner.labels.outcomes import labeloutcomes
from scanner.backtest.metrics import computeedgemetrics, printedgereport


def main():
    cfg = load_app_config()

    path1m = RAW_DIR / f"{cfg.symbol}_1m.parquet"
    path1h = RAW_DIR / f"{cfg.symbol}_1h.parquet"

    print("[backtest] Loading data...")
    df1m = load_parquet(str(path1m))
    df1h = load_parquet(str(path1h))
    print(f"[backtest] 1m rows: {len(df1m)}, range: {df1m['ts'].min()} -> {df1m['ts'].max()}")
    print(f"[backtest] 1h rows: {len(df1h)}, range: {df1h['ts'].min()} -> {df1h['ts'].max()}")

    print("[backtest] Detecting ALL sweep events (base logic)...")
    all_events = detectsweepevents(df1m, symbol=cfg.symbol, cfg=cfg)
    print(f"[backtest] Raw events detected: {len(all_events)}")

    # узкий фильтр по глубине и объёму
    tight_bps_min = 20.0
    tight_bps_max = 80.0
    tight_relvol_min = 2.5

    tight_events = [
        ev
        for ev in all_events
        if tight_bps_min <= getattr(ev, "sweepdepthbps", 0.0) <= tight_bps_max
        and getattr(ev, "relvolume", 0.0) >= tight_relvol_min
    ]
    print(f"[backtest] TIGHT events after filter: {len(tight_events)}")

    if not tight_events:
        print("[backtest] No tight events found. Stop.")
        return

    print("[backtest] Labelling outcomes for TIGHT events...")
    dflabeled = labeloutcomes(df1m, tight_events, cfg=cfg)
    print(f"[backtest] Labeled tight events: {len(dflabeled)}")

    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    out_parquet = SILVER_DIR / "labeled_events_tight.parquet"
    out_csv = SILVER_DIR / "labeled_events_tight.csv"
    dflabeled.to_parquet(out_parquet, index=False)
    dflabeled.to_csv(out_csv, index=False)
    print(f"[backtest] Saved {out_parquet}")
    print(f"[backtest] Saved {out_csv}")

    for h in cfg.outcome_horizons:
        col = f"ret_{h}b_bps"
        if col in dflabeled.columns:
            print("========================================================")
            print(f"EDGE REPORT {h}-bar horizon (TIGHT)")
            print("========================================================")
            metrics = computeedgemetrics(dflabeled, retcol=col)
            printedgereport(metrics, horizon=f"{h}b tight")

    if "reclaimconfirmed" in dflabeled.columns and "ret_10b_bps" in dflabeled.columns:
        confirmed = dflabeled[dflabeled["reclaimconfirmed"] == True]
        print(f"[backtest] Reclaim-confirmed tight events: {len(confirmed)}")
        if not confirmed.empty:
            print("========================================================")
            print("EDGE REPORT 10-bar horizon (TIGHT, RECLAIM CONFIRMED)")
            print("========================================================")
            m = computeedgemetrics(confirmed, retcol="ret_10b_bps")
            printedgereport(m, horizon="10b tight reclaim")


if __name__ == "__main__":
    main()
