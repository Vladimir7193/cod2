from __future__ import annotations

from typing import List, Optional
import pandas as pd

from scanner.events.sweep import detectsweepevents as _detect_sweep_events


# просто реэкспорт, чтобы остальной код мог импортировать SweepEvent из одного места
try:
    from scanner.events.sweep import SweepEvent  # если есть dataclass
except ImportError:
    SweepEvent = object  # заглушка, тип не критичен для backtest


def detectsweepevents(
    df: pd.DataFrame,
    symbol: Optional[str] = None,
    cfg=None,
    use_tight: bool = False,
) -> List[SweepEvent]:
    """
    Обёртка над scanner.events.sweep.detectsweepevents.
    use_tight пока игнорируется — узкий фильтр делаем в backtest.
    """
    if cfg is None:
        raise ValueError("cfg must be provided")

    if symbol is None:
        symbol = cfg.symbol

    # базовые события по существующей логике
    events = _detect_sweep_events(df, symbol=symbol, cfg=cfg)

    # use_tight сейчас не используем здесь (фильтруем в runbacktest)
    return events
