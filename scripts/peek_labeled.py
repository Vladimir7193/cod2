import pandas as pd

df = pd.read_parquet(r".\data\silver\labeled_events.parquet")
print(df.columns.tolist())
print(df[["htfbias","regime","volstate","session"]].head())
