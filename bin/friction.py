#!/usr/bin/env python3
"""friction.py — log ความหงุดหงิด/alert ผิด/สลิปหลุด ระหว่าง burn-in 7 วัน
usage: friction.py add "โน้ต" [--script ชื่อ] | list [--n 20] | today | count"""
import os, pathlib, sqlite3, sys, time
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "friction.db"
TZ = timezone(timedelta(hours=7))


def conn():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS friction(id INTEGER PRIMARY KEY, ts INTEGER, note TEXT, script TEXT DEFAULT '')")
    return c


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return 1
    c = conn()
    if a[0] == "add":
        note = " ".join(x for x in a[1:] if not x.startswith("--") and x != (a[a.index("--script") + 1] if "--script" in a else ""))
        script = a[a.index("--script") + 1] if "--script" in a else ""
        if not note.strip(): print("ต้องมีโน้ต"); return 1
        cur = c.execute("INSERT INTO friction(ts,note,script) VALUES(?,?,?)", (int(time.time()), note.strip(), script)); c.commit()
        print("logged #%d: %s" % (cur.lastrowid, note[:80]))
    elif a[0] == "list":
        n = int(a[a.index("--n") + 1]) if "--n" in a else 20
        for i, ts, note, sc in c.execute("SELECT id,ts,note,script FROM friction ORDER BY id DESC LIMIT ?", (n,)):
            print(f"#{i} {datetime.fromtimestamp(ts, TZ).strftime('%d/%m %H:%M')} {note[:100]}" + (f" [{sc}]" if sc else ""))
    elif a[0] == "today":
        day0 = int(datetime.now(TZ).replace(hour=0, minute=0, second=0, microsecond=0).timestamp())
        n = c.execute("SELECT count(*) FROM friction WHERE ts>=?", (day0,)).fetchone()[0]
        total = c.execute("SELECT count(*) FROM friction").fetchone()[0]
        print(f"friction วันนี้: {n} · ทั้งหมด: {total}")
    elif a[0] == "count":
        print(c.execute("SELECT count(*) FROM friction").fetchone()[0])
    else:
        print("usage: friction.py add \"note\" [--script X] | list | today | count"); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
