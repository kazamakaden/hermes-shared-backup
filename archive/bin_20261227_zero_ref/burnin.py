#!/usr/bin/env python3
"""burnin.py — 7-day real-life burn-in tracker (status / start)."""
import json, pathlib, sqlite3, sys, time
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
F = SH / "growth" / "burnin.json"
ICT = timezone(timedelta(hours=7))


def load():
    if F.exists():
        return json.loads(F.read_text())
    return None


def start(days=7):
    if F.exists():
        d = load(); print("already started:", d); return 0
    now = int(time.time())
    d = {"start": now, "days": days, "end": now + days * 86400,
         "started": datetime.fromtimestamp(now, ICT).strftime("%Y-%m-%d %H:%M %Z")}
    F.write_text(json.dumps(d, ensure_ascii=False))
    print("burn-in started:", d["started"], "->", days, "days")
    return 0


def q(db, sql, args=()):
    try:
        c = sqlite3.connect(f"file:{SH/'growth'/db}?mode=ro", uri=True)
        return c.execute(sql, args).fetchall()
    except Exception:
        return []


def status():
    d = load()
    if not d:
        print("no burn-in started"); return 1
    now = int(time.time())
    day = int((now - d["start"]) // 86400) + 1
    left = max(0, int((d["end"] - now) // 86400))
    fric = q("friction.db", "SELECT COUNT(*) FROM friction WHERE ts>=?", (d["start"],))
    n_fric = fric[0][0] if fric else 0
    calls = q("cost.db", "SELECT COUNT(*), COALESCE(SUM(usd),0) FROM calls WHERE ts>=?", (d["start"],))
    n_calls, usd = calls[0] if calls else (0, 0.0)
    tx = q("money.db", "SELECT COUNT(*) FROM txns WHERE ts>=?", (d["start"],))
    n_tx = tx[0][0] if tx else 0
    print(f"burn-in day {day}/{d['days']} · started {d['started']} · left {left}d")
    print(f"  friction {n_fric} · llm calls {n_calls} · usd {usd:.4f} · money txns {n_tx}")
    return 0


def main(argv):
    cmd = argv[0] if argv else "status"
    if cmd == "start":
        return start()
    if cmd == "status":
        return status()
    print("usage: burnin.py start|status"); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
