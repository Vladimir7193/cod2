import json
from pathlib import Path
from collections import Counter

path = Path("signals_log.jsonl")
if not path.exists():
    print("signals_log.jsonl not found")
    raise SystemExit

rows = []
with path.open("r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        rows.append(json.loads(line))

print("Total signals:", len(rows))
print("Last 10 symbols:", [r.get("symbol") for r in rows[-10:]])

# грубая статистика по depth/rel_vol/atr_norm
def get(field, r, default=None):
    return r.get(field, r.get("repr", "")).get(field, default) if isinstance(r.get(field), dict) else r.get(field, default)

depths = [r.get("sweepdepthbps") for r in rows if "sweepdepthbps" in r]
relvols = [r.get("relvolume") or r.get("rel_vol") for r in rows if ("relvolume" in r or "rel_vol" in r)]
if depths:
    print("depth bps: min=", min(depths), "max=", max(depths))
if relvols:
    print("rel_vol: min=", min(relvols), "max=", max(relvols))

sym_counts = Counter(r.get("symbol") for r in rows)
print("Top symbols:", sym_counts.most_common(10))
