#!/usr/bin/env python3
"""crm_lite.py — lightweight personal network & follow-up memory.

usage:
  crm_lite.py add "Name" --note "context" --followup YYYY-MM-DD
  crm_lite.py list [--due]
  crm_lite.py done ID
  crm_lite.py check [--dry]      (alert due follow-ups via notify_router; cron daily 08:00)
"""
import argparse, pathlib, sqlite3, sys, time
from datetime import datetime, timezone, timedelta

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "crm.db"
ICT = timezone(timedelta(hours=7))


def con():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=5)
    c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA busy_timeout=5000")
    c.execute("""CREATE TABLE IF NOT EXISTS contacts(id INTEGER PRIMARY KEY, name TEXT, note TEXT DEFAULT '',
                 followup TEXT DEFAULT '', created INTEGER, done INTEGER DEFAULT 0)""")
    return c


def cmd_add(a):
    c = con()
    c.execute("INSERT INTO contacts(name,note,followup,created) VALUES(?,?,?,?)",
              (a.name, a.note or "", a.followup or "", int(time.time())))
    c.commit(); print("contact saved:", a.name, a.followup or "")


def cmd_list(a):
    c = con(); today = datetime.now(ICT).strftime("%Y-%m-%d")
    for r in c.execute("SELECT id,name,note,followup,done FROM contacts ORDER BY id DESC LIMIT 30"):
        if a.due and (r[4] or not r[3] or r[3] > today): continue
        print(f"#{r[0]} {r[1]} | {r[3] or '-'} | done={r[4]} | {r[2][:80]}")


def cmd_done(a):
    c = con(); c.execute("UPDATE contacts SET done=1 WHERE id=?", (a.id,)); c.commit(); print("done", a.id)


def cmd_check(a):
    c = con(); today = datetime.now(ICT).strftime("%Y-%m-%d")
    rows = c.execute("SELECT id,name,note,followup FROM contacts WHERE done=0 AND followup<>'' AND followup<=?", (today,)).fetchall()
    if not rows: print("silent: no follow-ups due"); return 0
    for r in rows:
        msg = f"👤 follow-up due: {r[1]} ({r[3]}) — {r[2][:120]}"
        print(msg)
        if not a.dry:
            sys.path.insert(0, str(SH / "bin"))
            try:
                import notify_router
                notify_router.send("P1", "crm_lite", msg)
            except Exception as e:
                print("router err", e)
    return 0


def main(argv):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("add"); p.add_argument("name"); p.add_argument("--note"); p.add_argument("--followup"); p.set_defaults(fn=cmd_add)
    p = sub.add_parser("list"); p.add_argument("--due", action="store_true"); p.set_defaults(fn=cmd_list)
    p = sub.add_parser("done"); p.add_argument("id", type=int); p.set_defaults(fn=cmd_done)
    p = sub.add_parser("check"); p.add_argument("--dry", action="store_true"); p.set_defaults(fn=cmd_check)
    a = ap.parse_args(argv)
    if not getattr(a, "fn", None): ap.print_help(); return 0
    a.fn(a); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
