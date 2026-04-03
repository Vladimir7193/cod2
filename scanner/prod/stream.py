import asyncio
import json
import time
from collections import deque
from pathlib import Path
import json as _json

import pandas as pd
import websockets

from scanner.config import load_app_config
from scanner.events.sweep import detect_sweep_events
from scanner.prod.telegram import sendsignal

BUFFERSIZE = 200
LOG_PATH = Path("signals_log.jsonl")


def empty_df() -> pd.DataFrame:
    return pd.DataFrame(columns=["ts", "open", "high", "low", "close", "volume"])


def append_signal_log(ev, status: str, symbol: str) -> None:
    try:
        record = getattr(ev, "todict", lambda: {})()
    except Exception:
        record = {}
    if not record:
        record = {"repr": repr(ev)}
    record.update(
        status=status,
        symbol=symbol,
    )
    try:
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(_json.dumps(record) + "\n")
    except Exception as log_exc:
        print("Signal log error:", log_exc)


class LiveScanner:
    def __init__(self, cfg) -> None:
        self.cfg = cfg
        self.bars = deque(maxlen=BUFFERSIZE)
        self.published_events = set()
        self.start_time = time.time()
        self.signal_count = 0

    def bars_to_df(self) -> pd.DataFrame:
        if not self.bars:
            return empty_df()
        return pd.DataFrame(list(self.bars))

    def on_closed_bar(self, bar: dict) -> None:
        self.bars.append(bar)
        # лог последней свечи
        print(f"BAR {self.cfg.symbol} ts={bar['ts']} o={bar['open']} h={bar['high']} l={bar['low']} c={bar['close']} v={bar['volume']}")
        df = self.bars_to_df()
        print(f"LEN {self.cfg.symbol} df={len(df)}")

        lookback = getattr(self.cfg, "swing_lookback", 20)
        if len(df) < lookback + 5:
            return

        events = detect_sweep_events(df, symbol=self.cfg.symbol)
        print(f"events for {self.cfg.symbol}: {len(events)}")

        for ev in events:
            key = str(getattr(ev, "tsevent", getattr(ev, "ts_event", "")))
            if key in self.published_events:
                continue

            reclaim_ok = getattr(ev, "reclaimconfirmed", getattr(ev, "reclaim_confirmed", True))
            if not reclaim_ok:
                continue

            self.published_events.add(key)
            self.signal_count += 1

            ok = sendsignal(ev, self.cfg)
            status = "sent" if ok else "stdout"
            print(f"SIGNAL {status.upper()} {ev}")
            append_signal_log(ev, status=status, symbol=self.cfg.symbol)

    async def run(self) -> None:
        ws_url = getattr(self.cfg, "bybit_ws_url", "wss://stream.bybit.com/v5/public/linear")
        topic = f"kline.1.{self.cfg.symbol}"
        submsg = json.dumps({"op": "subscribe", "args": [topic]})

        print(f"LiveScanner Connecting to {ws_url} for {self.cfg.symbol} ...")

        while True:
            try:
                async with websockets.connect(ws_url, ping_interval=20, ping_timeout=10) as ws:
                    await ws.send(submsg)
                    print(f"LiveScanner Subscribed to {topic}")

                    async for raw in ws:
                        msg = json.loads(raw)
                        data_list = msg.get("data", [])

                        for kline in data_list:
                            if not kline.get("confirm", False):
                                continue

                            bar = {
                                "ts": pd.to_datetime(int(kline["start"]), unit="ms", utc=True),
                                "open": float(kline["open"]),
                                "high": float(kline["high"]),
                                "low": float(kline["low"]),
                                "close": float(kline["close"]),
                                "volume": float(kline["volume"]),
                            }
                            self.on_closed_bar(bar)

            except Exception as e:
                print(f"LiveScanner WS error for {self.cfg.symbol}: {e}. Reconnecting in 5s...")
                await asyncio.sleep(5)


def runlive() -> None:
    cfg = load_app_config()
    asyncio.run(LiveScanner(cfg).run())
