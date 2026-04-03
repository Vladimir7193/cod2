import os
import sys
import json
import yaml
import asyncio
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scanner.config import load_app_config
from scanner.prod.stream import LiveScanner


def load_symbols():
    path = Path(__file__).resolve().parents[1] / "configs" / "symbols.yaml"
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    symbols = data.get("symbols", [])
    out = []
    for s in symbols:
        if isinstance(s, str):
            out.append(s)
        elif isinstance(s, dict) and s.get("symbol"):
            if s.get("enabled", True):
                out.append(s["symbol"])
    return out


async def run_all():
    base_cfg = load_app_config()
    symbols = load_symbols()

    if not symbols:
        print("No symbols found in configs/symbols.yaml")
        return

    print("=" * 50)
    print(" MULTI SYMBOL PAPER SCANNER ")
    print("=" * 50)
    print("Symbols:", ", ".join(symbols))
    print("=" * 50)

    tasks = []
    for symbol in symbols:
        cfg = load_app_config()
        cfg.symbol = symbol
        scanner = LiveScanner(cfg)
        tasks.append(asyncio.create_task(scanner.run(), name=symbol))

    results = await asyncio.gather(*tasks, return_exceptions=True)
    for symbol, result in zip(symbols, results):
        if isinstance(result, Exception):
            print(f"[{symbol}] stopped with error: {result}")


if __name__ == "__main__":
    asyncio.run(run_all())
