from dataclasses import dataclass
from pathlib import Path
import yaml

BASE_DIR = Path(__file__).resolve().parents[1]
CONFIGS_DIR = BASE_DIR / "configs"

APP_CONFIG_PATH = CONFIGS_DIR / "app.yaml"
THRESHOLDS_PATH = CONFIGS_DIR / "thresholds.yaml"
SYMBOLS_PATH = CONFIGS_DIR / "symbols.yaml"
SESSIONS_PATH = CONFIGS_DIR / "sessions.yaml"


@dataclass
class AppConfig:
    symbol: str
    tf: str
    htf: str
    lookback_days: int
    paper_mode: bool
    position_size_usd: float
    max_position_size_usd: float
    health_port: int
    prometheus_port: int
    outcome_horizons: list[int]

    # дополнительные поля из thresholds.yaml
    sweep_bps_min: float = 15.0
    sweep_bps_max: float = 40.0
    sweep_lookback_bars: int = 20

    tight_sweep_bps_min: float = 20.0
    tight_sweep_bps_max: float = 80.0
    tight_sweep_relvol_min: float = 2.5

    reclaim_bars: int = 2

    volume_median_window: int = 20

    atr_period: int = 14
    atr_min_normalized_bps: float = 8.0
    atr_max_normalized_bps: float = 40.0

    wick_body_ratio_min: float = 1.0  # базовый порог по свечке


def _load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_app_config() -> AppConfig:
    cfg = _load_yaml(APP_CONFIG_PATH)
    data = cfg["data"]
    exec_cfg = cfg["execution"]
    mon = cfg["monitoring"]
    backtest_cfg = cfg.get("backtest", {})
    thr = _load_yaml(THRESHOLDS_PATH)

    sweep = thr.get("sweep", {})
    tight_sweep = thr.get("tight_sweep", {})
    volume = thr.get("volume", {})
    reclaim = thr.get("reclaim", {})
    atr = thr.get("atr", {})

    return AppConfig(
        symbol=data["symbol"],
        tf=data["tf"],
        htf=data["htf"],
        lookback_days=data["lookback_days"],
        paper_mode=exec_cfg["paper_mode"],
        position_size_usd=exec_cfg["position_size_usd"],
        max_position_size_usd=exec_cfg["max_position_size_usd"],
        health_port=mon["health_port"],
        prometheus_port=mon["prometheus_port"],
        outcome_horizons=backtest_cfg.get("outcome_horizons", [5, 10, 20]),
        sweep_bps_min=sweep.get("bps_min", 15.0),
        sweep_bps_max=sweep.get("bps_max", 40.0),
        sweep_lookback_bars=sweep.get("lookback_bars", 20),
        tight_sweep_bps_min=tight_sweep.get("bps_min", 20.0),
        tight_sweep_bps_max=tight_sweep.get("bps_max", 80.0),
        tight_sweep_relvol_min=tight_sweep.get("relvol_min", 2.5),
        reclaim_bars=reclaim.get("max_bars", 2),
        volume_median_window=volume.get("median_window", 20),
        atr_period=atr.get("period", 14),
        atr_min_normalized_bps=atr.get("min_normalized_bps", 8.0),
        atr_max_normalized_bps=atr.get("max_normalized_bps", 40.0),
    )


# директории данных
RAW_DIR = BASE_DIR / "data" / "raw"
SILVER_DIR = BASE_DIR / "data" / "silver"
RAW_DIR.mkdir(parents=True, exist_ok=True)
SILVER_DIR.mkdir(parents=True, exist_ok=True)
