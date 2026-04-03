import pandas as pd
from pathlib import Path

df = pd.read_csv(Path("data/silver/labeled_events.csv"))

# более мягкие условия:
#  - глубина >= 10 bps
#  - relvolume >= 2.0
tight = df[
    (df["sweepdepthbps"] >= 10.0)
    & (df["relvolume"] >= 2.0)
]

print("All events:", len(df), " | tight events:", len(tight))

cols = ["tsevent","side","sweepdepthbps","relvolume","ret10bbps"]
print(tight[cols].tail(10))

rets = tight["ret10bbps"].dropna()
if rets.empty:
    print("No tight returns")
else:
    winners = rets[rets > 0]
    losers = rets[rets <= 0]
    hitrate = len(winners) / len(rets)
    avgwin = winners.mean() if len(winners) else 0
    avgloss = losers.mean() if len(losers) else 0
    expectancy = hitrate * avgwin + (1 - hitrate) * avgloss
    print("TIGHT 10b: n=", len(rets), "hitrate=", round(hitrate,4), "exp=", round(expectancy,2))
