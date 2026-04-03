from pathlib import Path
from typing import Optional

import pandas as pd
import pyarrow.parquet as pq

from scanner.config import RAW_DIR


def save_parquet(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=True)


def load_parquet(path: Path) -> pd.DataFrame:
    return pd.read_parquet(path)


def get_ohlcv_path(symbol: str, tf: str) -> Path:
    return RAW_DIR / f"{symbol}_{tf}.parquet"
