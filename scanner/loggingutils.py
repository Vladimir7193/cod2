import logging
import logging.config
from pathlib import Path
import yaml

from scanner.config import CONFIGS_DIR


def setup_logging(config_path: str = "logging.yaml") -> None:
    path = Path(config_path)
    if not path.is_absolute():
        path = CONFIGS_DIR / config_path

    if path.exists():
        with path.open("r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        logging.config.dictConfig(config)
    else:
        logging.basicConfig(level=logging.INFO)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
