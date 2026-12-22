#!/usr/bin/env python3
"""money_guard.py — บิล/รายจ่ายประจำ · add NAME AMOUNT DUE_DAY [NOTE] · list · due [--days N] [--dry]"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import calendar, pathlib, sqlite3
from datetime import date
import requests
SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
ENVF = pathlib.Path("/root/.hermes/.env"); CH = os.environ.get("WATCHDOG_ALERT_CHANNEL", "1571003475179868270")
DB = SH / "growth" / "money.db"
def env(k):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v
def conn():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS bills(id INTEGER PRIMARY KEY, name TEXT, amount REAL, due_day INTEGER, note TEXT)")
    return c
def next_due(day, today):
    for i in range(3):
        y, m = today.year + (today.month - 1 + i) // 12, (today.month - 1 + i) % 12 + 1
        d = date(y, m, min(day, calendar.monthrange(y, m)[1]))
        if d >= today: return d
def main():
    a, c, today = sys.argv[1:], conn(), date.today()
    if a[0] == "add":
        n, amt, day = a[1], float(a[2]), int(a[3])
        cur = c.execute("INSERT INTO bills(name,amount,due_day,note) VALUES(?,?,?,?)", (n, amt, day, a[4] if len(a) > 4 else ""))
        c.commit(); print(f"added id={cur.lastrowid} {n} {amt} due_day={day}")
    elif a[0] == "list":
        rows = c.execute("SELECT id,name,amount,due_day,note FROM bills ORDER BY due_day").fetchall()
        print(f"{len(rows)} bills")
        for r in rows: print(f"#{r[0]} {r[1]} | {r[2]:.2f} | วันที่ {r[3]} | {r[4]}")
    elif a[0] == "due":
        days = int(a[a.index("--days") + 1]) if "--days" in a else 3
        rows = c.execute("SELECT id,name,amount,due_day FROM bills ORDER BY due_day").fetchall()
        hit = [(r[0], r[1], r[2], next_due(r[3], today)) for r in rows]
        hit = [h for h in hit if (h[3] - today).days <= days]
        if not hit: print(f"silent: ไม่มีบิลครบกำหนดใน {days} วัน"); return 0
        lines = [f"#{h[0]} {h[1]} {h[2]:.2f} ครบ {h[3].isoformat()} (อีก {(h[3]-today).days} วัน)" for h in hit]
        print(f"due {len(hit)}:"); [print(" ", l) for l in lines]
        if "--dry" in a: return 0
        msg = "💰 **money_guard — บิลใกล้ครบกำหนด**\n" + "\n".join(lines)
        r = requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                          headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                          json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
        print("posted", r.status_code)
    else: print("usage: money_guard.py add NAME AMOUNT DUE_DAY [NOTE] | list | due [--days N] [--dry]")
    return 0
if __name__ == "__main__":
    sys.exit(main())
