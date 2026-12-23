#!/usr/bin/env python3
"""notify_router.py — priority router for Agent Ka alerts.

Tiers (Kamin, Dec 2026):
  P0  immediate 24/7  — SSH login, disk critically low, SSL <=3 days, failed backup
  P1  daytime only    — money in/out, Decision Cards, slip [NEED_CHECK]
  P2  batched digest  — news summaries, minor cooldowns, routine stats

Usage:
  notify_router.py send --sev P0 --src disk_check --text "message"
  notify_router.py flush        # send queued items as one digest (cron 07:30 / 21:00 ICT)
  notify_router.py stats
Importable: from notify_router import send; send("P1", "money_guard", msg)
"""
import argparse, os, pathlib, sqlite3, sys, time
_d = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if p and os.path.realpath(p) != os.path.realpath(_d)]
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "notify_queue.db"
ENVF = pathlib.Path("/root/.hermes/.env")
ICT = timezone(timedelta(hours=7))
DEFAULT_CH = "1570364356351234068"


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="):
                v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return v or d


def con():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=5)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA busy_timeout=5000")
    c.execute("""CREATE TABLE IF NOT EXISTS queue(
                   id INTEGER PRIMARY KEY, ts INTEGER, sev TEXT, src TEXT,
                   text TEXT, sent INTEGER DEFAULT 0, sent_ts INTEGER, channel TEXT)""")
    return c


def post(channel, msg):
    try:
        import requests
        r = requests.post(f"https://discord.com/api/v10/channels/{channel}/messages",
                          headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                          json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=20)
        return r.status_code
    except Exception as e:
        print("post error:", repr(e))
        return 0


def send(sev, src, text, channel=None, force=False):
    sev = (sev or "P1").upper()
    ch = channel or env("DISCORD_HOME_CHANNEL", DEFAULT_CH)
    c = con()
    now = int(time.time())
    if c.execute("SELECT 1 FROM queue WHERE src=? AND text=? AND ts>?", (src, text, now - 600)).fetchone():
        print("dup-skip")
        return 0
    hour = datetime.now(ICT).hour
    immediate = force or sev == "P0" or (sev == "P1" and 7 <= hour < 22)
    if immediate:
        code = post(ch, text)
        if 200 <= code < 300:
            c.execute("INSERT INTO queue(ts,sev,src,text,sent,sent_ts,channel) VALUES(?,?,?,?,1,?,?)",
                      (now, sev, src, text, now, ch))
            c.commit(); print("sent", code); return 0
        c.execute("INSERT INTO queue(ts,sev,src,text,sent,channel) VALUES(?,?,?,?,0,?)",
                  (now, sev, src, text, ch))
        c.commit(); print("post failed", code, "-> queued"); return 1
    c.execute("INSERT INTO queue(ts,sev,src,text,sent,channel) VALUES(?,?,?,?,0,?)",
              (now, sev, src, text, ch))
    c.commit(); print("queued", sev); return 0


def flush():
    c = con()
    now = int(time.time())
    rows = c.execute("SELECT id, ts, sev, src, text, channel FROM queue WHERE sent=0 ORDER BY id").fetchall()
    if not rows:
        print("nothing to flush"); return 0
    ch = rows[0][5] or env("DISCORD_HOME_CHANNEL", DEFAULT_CH)
    lines = [f"🗒️ สรุปรวม {len(rows)} รายการ"]
    for r in rows:
        lines.append(f"• [{r[2]}] {r[3]}: {r[4][:500]}")
    msg = "\n".join(lines)[:1900]
    code = post(ch, msg)
    if 200 <= code < 300:
        c.executemany("UPDATE queue SET sent=1, sent_ts=? WHERE id=?", [(now, r[0]) for r in rows])
        c.commit(); print("flushed", len(rows), code); return 0
    print("flush failed", code); return 1


def stats():
    c = con()
    total = c.execute("SELECT COUNT(*) FROM queue").fetchone()[0]
    pending = c.execute("SELECT COUNT(*) FROM queue WHERE sent=0").fetchone()[0]
    by = c.execute("SELECT sev, COUNT(*) FROM queue GROUP BY sev").fetchall()
    print(f"notify_queue: total {total} · pending {pending} · by sev {dict(by)}")
    for r in c.execute("SELECT id, sev, src, substr(text,1,80), sent FROM queue ORDER BY id DESC LIMIT 5"):
        print("  ", r)
    return 0


def main(argv):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("send"); s.add_argument("--sev", default="P1"); s.add_argument("--src", default="cli")
    s.add_argument("--text", required=True); s.add_argument("--force", action="store_true")
    sub.add_parser("flush"); sub.add_parser("stats")
    a = ap.parse_args(argv)
    if a.cmd == "send": return send(a.sev, a.src, a.text, force=a.force)
    if a.cmd == "flush": return flush()
    if a.cmd == "stats": return stats()
    ap.print_help(); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
