#!/usr/bin/env python3
"""
Download BTCUSDT 1m + 1h history and save to Parquet.
Usage: python scripts/downloadhistory.py --days 60 --symbol BTCUSDT
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scanner.data.loaders import fetchhistory, saveparquet
from scanner.data.quality import checkohlcv


parser = argparse.ArgumentParser()
parser.add_argument("--days", type=int, default=30)
parser.add_argument("--symbol", type=str, default="BTCUSDT")
args = parser.parse_args()

os.makedirs("data/raw", exist_ok=True)

print(f"Downloading {args.symbol} 1m {args.days} days...")
df1m = fetchhistory(symbol=args.symbol, interval="1", days=args.days)
q = checkohlcv(df1m)
print(f"1m quality: {q}")
saveparquet(df1m, f"data/raw/{args.symbol}_1m.parquet")
print(f"Saved {len(df1m)} rows to data/raw/{args.symbol}_1m.parquet")

print(f"Downloading {args.symbol} 1h...")
df1h = fetchhistory(symbol=args.symbol, interval="60", days=args.days)
saveparquet(df1h, f"data/raw/{args.symbol}_1h.parquet")
print(f"Saved {len(df1h)} rows to data/raw/{args.symbol}_1h.parquet")
