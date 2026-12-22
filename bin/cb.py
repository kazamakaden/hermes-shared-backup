#!/usr/bin/env python3
"""cb.py — circuit breaker ของ engine API · SQLite growth/cb.db
usage: cb.py check NAME        (exit 0 = ใช้ได้, exit 2 = อยู่ cooldown)
       cb.py fail NAME STATUS [MSG]
       cb.py ok NAME
       cb.py status
       cb.py reset [NAME]
กติกา: 401/402/403 -> cooldown 6 ชม. · 429 -> 15 นาที · อื่น ๆ -> 2 นาที · แจ้ง Discord ครั้งเดียวตอนเปลี่ยนเป็น down"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import os, pathlib, sqlite3, sys, time

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "cb.db"
ENVF = pathlib.Path("/root/.hermes/.env")
CH = os.environ.get("WATCHDOG_ALERT_CHANNEL", "1571003475179868270")


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def conn():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS health(name TEXT PRIMARY KEY, state TEXT, cooldown_until INTEGER, "
              "fails INTEGER, last_status TEXT, last_msg TEXT, updated INTEGER)")
    return c


def notify(msg):
    try:
        import requests
        requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
    except Exception:
        pass


def cooldown_for(status):
    s = str(status)
    if s in ("401", "402", "403"): return 6 * 3600, "6h"
    if s == "429": return 15 * 60, "15m"
    return 120, "2m"


def row(c, name):
    return c.execute("SELECT state,cooldown_until,fails FROM health WHERE name=?", (name,)).fetchone()


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return 0
    c, cmd, now = conn(), a[0], int(time.time())
    if cmd == "check":
        r = row(c, a[1])
        if r and r[0] == "down" and (r[1] or 0) > now:
            print(f"{a[1]}: cooldown {int((r[1]-now)/60)+1} นาที (status {r[2]})"); return 2
        return 0
    if cmd == "fail":
        name, st = a[1], a[2]
        msg = " ".join(a[3:])[:300]
        dur, human = cooldown_for(st)
        prev = row(c, name)
        c.execute("INSERT INTO health(name,state,cooldown_until,fails,last_status,last_msg,updated) VALUES(?,?,?,?,?,?,?) "
                  "ON CONFLICT(name) DO UPDATE SET state='down',cooldown_until=excluded.cooldown_until,fails=fails+1,"
                  "last_status=excluded.last_status,last_msg=excluded.last_msg,updated=excluded.updated",
                  (name, "down", now + dur, 1, str(st), msg, now))
        c.commit()
        if not prev or prev[0] != "down" or (prev[1] or 0) <= now:
            notify(f"⛔ circuit breaker: **{name}** ล่ม (status {st}) → cooldown {human}")
        print(f"{name}: down {human} (status {st})")
        return 0
    if cmd == "ok":
        c.execute("INSERT INTO health(name,state,cooldown_until,fails,last_status,last_msg,updated) VALUES(?,?,?,?,?,?,?) "
                  "ON CONFLICT(name) DO UPDATE SET state='ok',cooldown_until=0,last_status='200',updated=excluded.updated",
                  (a[1], "ok", 0, 0, "200", "", now)); c.commit()
        print(f"{a[1]}: ok"); return 0
    if cmd == "status":
        for n, s, cu, f, ls, lm, up in c.execute("SELECT name,state,cooldown_until,fails,last_status,last_msg,updated FROM health ORDER BY name"):
            left = max(0, (cu or 0) - now)
            print(f"{n:10} {s:5} left={left//60}m fails={f} last={ls} {lm[:60]}")
        return 0
    if cmd == "reset":
        if len(a) > 1: c.execute("DELETE FROM health WHERE name=?", (a[1],))
        else: c.execute("DELETE FROM health")
        c.commit(); print("reset"); return 0
    print("unknown cmd"); return 1


if __name__ == "__main__":
    sys.exit(main())
