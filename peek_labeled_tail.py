import pandas as pd
from pathlib import Path

df = pd.read_csv(Path("data/silver/labeled_events.csv"))
cols = ["tsevent","side","reflevel","sweepextreme","sweepdepthbps","relvolume","ret10bbps"]
print(df[cols].tail(10))
