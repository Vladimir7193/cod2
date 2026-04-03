import pandas as pd
from pathlib import Path

symbol = "NEARUSDT"
ts_event = pd.Timestamp("2026-04-03 08:09:00+00:00")

path = Path("data/raw") / f"{symbol}_1m.parquet"
df = pd.read_parquet(path)

start = ts_event - pd.Timedelta("1H")
end = ts_event + pd.Timedelta("1H")

chunk = df[(df["ts"] >= start) & (df["ts"] <= end)].copy()
print("Rows in chunk:", len(chunk), "range:", chunk["ts"].min(), "->", chunk["ts"].max())

out = Path("data/research")
out.mkdir(parents=True, exist_ok=True)
csv_path = out / f"{symbol}_around_{ts_event.strftime('%Y%m%d_%H%M')}.csv"
chunk.to_csv(csv_path, index=False)
print("Saved to", csv_path)
