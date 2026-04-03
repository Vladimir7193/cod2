from __future__ import annotations

from dataclasses import dataclass
import pandas as pd


@dataclass
class SweepEvent:
    symbol: str
    tsevent: pd.Timestamp
    eventtype: str
    side: str
    reflevel: float
    sweepextreme: float
    sweepdepthbps: float
    reclaimconfirmed: bool
    reclaimbars: int
    relvolume: float
    atrnorm: float
    wickbodyratio: float
    dailyopendistbps: float
    barindex: int

    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "tsevent": str(self.tsevent),
            "eventtype": self.eventtype,
            "side": self.side,
            "reflevel": round(float(self.reflevel), 2),
            "sweepextreme": round(float(self.sweepextreme), 2),
            "sweepdepthbps": round(float(self.sweepdepthbps), 2),
            "reclaimconfirmed": bool(self.reclaimconfirmed),
            "reclaimbars": int(self.reclaimbars),
            "relvolume": round(float(self.relvolume), 3),
            "atrnorm": round(float(self.atrnorm), 3),
            "wickbodyratio": round(float(self.wickbodyratio), 3),
            "dailyopendistbps": round(float(self.dailyopendistbps), 2),
            "barindex": int(self.barindex),
        }
