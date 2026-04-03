from typing import Dict, Any

import pandas as pd


def check_ohlcv(df: pd.DataFrame) -> Dict[str, Any]:
    issues = []
    missing = df.isnull().sum()
    if missing.any():
        issues.append({"type": "missing_values", "detail": missing[missing > 0].to_dict()})

    if df.index.duplicated().any():
        issues.append({"type": "duplicate_timestamps"})

    result = {
        "valid": len(issues) == 0,
        "rows": len(df),
        "start": df.index[0] if len(df) else None,
        "end": df.index[-1] if len(df) else None,
        "issues": issues,
    }
    return result
