from __future__ import annotations

import os
import requests

EMOJI = {"long": "🟢", "short": "🔴"}

session = requests.Session()
_proxy = os.getenv("TELEGRAM_PROXY", "")
if _proxy:
    session.proxies.update({
        "http": _proxy,
        "https": _proxy,
    })


def build_message(ev) -> str:
    e = EMOJI.get(getattr(ev, "side", ""), "📣")
    return (
        f"{e} {getattr(ev, 'eventtype', getattr(ev, 'event_type', ''))}\n"
        f"symbol={getattr(ev, 'symbol', '')}\n"
        f"time={getattr(ev, 'tsevent', getattr(ev, 'ts_event', ''))}\n"
        f"side={getattr(ev, 'side', '')}\n"
        f"type={getattr(ev, 'eventtype', getattr(ev, 'event_type', ''))}\n"
        f"depth={getattr(ev, 'sweepdepthbps', '')}\n"
        f"rel_vol={getattr(ev, 'relvolume', '')}\n"
        f"atr_norm={getattr(ev, 'atrnorm', getattr(ev, 'atrnormrange', ''))}\n"
        f"session={getattr(ev, 'session', '')}\n"
        f"htf_bias={getattr(ev, 'htfbias', '')}\n"
    )


def sendsignal(ev, cfg=None) -> bool:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "")

    msg = build_message(ev)

    # fallback: нет токена/чата — только stdout
    if not token or not chat_id:
        print("?? SIGNAL")
        print(msg)
        print("SIGNAL STDOUT", ev)
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": msg}

    try:
        r = session.post(url, json=payload, timeout=20)
        ok = r.status_code == 200 and r.json().get("ok", False)
        if not ok:
            print("Telegram response:", r.text)
        return ok
    except Exception as exc:
        print("Telegram error:", exc)
        print("?? SIGNAL")
        print(msg)
        print("SIGNAL STDOUT", ev)
        return False
