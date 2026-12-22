#!/usr/bin/env python3
"""cost_log.py — บันทึกทุกการเรียก LLM/API ลง growth/cost.db
usage: cost_log.py log --script X --provider P --model M --in N --out N --ms N [--status ok|err]
       cost_log.py today        สรุปของวันนี้ (ใช้ต่อใน 21:00 summary)
"""
import argparse, pathlib, sqlite3, sys, time
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "cost.db"
TZ = timezone(timedelta(hours=7))
PRICES = {  # USD ต่อ 1M tokens (in, out) — ตัวที่ฟรีใส่ 0
    "gemini-helium": (0.0, 0.0), "gemini": (0.0, 0.0), "cf": (0.0, 0.0), "cerebras": (0.0, 0.0),
    "deepseek-flash": (0.15, 0.60), "deepseek-chat": (0.15, 0.60), "deepseek-v4-pro": (0.5, 2.0),
}


def conn():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS calls(id INTEGER PRIMARY KEY, ts INTEGER, script TEXT, provider TEXT, "
              "model TEXT, tokens_in INTEGER, tokens_out INTEGER, usd REAL, ms INTEGER, status TEXT)")
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["log", "today"])
    ap.add_argument("--script", default="?"); ap.add_argument("--provider", default="?")
    ap.add_argument("--model", default="?"); ap.add_argument("--in", dest="tin", type=int, default=0)
    ap.add_argument("--out", dest="tout", type=int, default=0); ap.add_argument("--ms", type=int, default=0)
    ap.add_argument("--status", default="ok"); ap.add_argument("--usd", type=float, default=None)
    a = ap.parse_args()
    c = conn()
    if a.cmd == "log":
        pin, pout = PRICES.get(a.model, (0.0, 0.0))
        usd = a.usd if a.usd is not None else (a.tin * pin + a.tout * pout) / 1e6
        c.execute("INSERT INTO calls(ts,script,provider,model,tokens_in,tokens_out,usd,ms,status) VALUES(?,?,?,?,?,?,?,?,?)",
                  (int(time.time()), a.script, a.provider, a.model, a.tin, a.tout, usd, a.ms, a.status))
        c.commit(); return 0
    day0 = int(datetime.now(TZ).replace(hour=0, minute=0, second=0, microsecond=0).timestamp())
    n, usd, ok = c.execute("SELECT count(*), coalesce(sum(usd),0), coalesce(sum(status='ok'),0) FROM calls WHERE ts>=?",
                           (day0,)).fetchone()
    if not n: print("API วันนี้: 0 calls · $0.00 · —"); return 0
    print(f"API วันนี้: {n} calls · ${usd:.4f} · success {ok}/{n} ({ok*100//n}%)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
