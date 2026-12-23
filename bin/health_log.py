#!/usr/bin/env python3
"""health_log.py — personal health metrics / symptoms / meds with reminders.

usage:
  health_log.py metric NAME VALUE [--unit u] [--kind lab|bp|weight] [--note n]
  health_log.py sym "ข้อความ" [--sev 1-10]
  health_log.py med NAME --dose "1 เม็ด" --refill YYYY-MM-DD
  health_log.py trend [NAME]
  health_log.py check [--dry]      (refill due → notify_router P1)
"""
import argparse, pathlib, sqlite3, sys, time
from datetime import datetime, timezone, timedelta

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "health.db"
ICT = timezone(timedelta(hours=7))


def con():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=5)
    c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA busy_timeout=5000")
    c.execute("""CREATE TABLE IF NOT EXISTS metrics(id INTEGER PRIMARY KEY, ts INTEGER, kind TEXT DEFAULT 'lab',
                 name TEXT, value REAL, unit TEXT DEFAULT '', note TEXT DEFAULT '')""")
    c.execute("""CREATE TABLE IF NOT EXISTS symptoms(id INTEGER PRIMARY KEY, ts INTEGER, text TEXT, sev INTEGER DEFAULT 0)""")
    c.execute("""CREATE TABLE IF NOT EXISTS meds(id INTEGER PRIMARY KEY, name TEXT, dose TEXT DEFAULT '',
                 refill TEXT DEFAULT '', notified INTEGER DEFAULT 0, active INTEGER DEFAULT 1)""")
    return c


def cmd_metric(a):
    c = con(); c.execute("INSERT INTO metrics(ts,kind,name,value,unit,note) VALUES(?,?,?,?,?,?)",
                         (int(time.time()), a.kind, a.name, a.value, a.unit or "", a.note or ""))
    c.commit(); print("metric:", a.name, a.value, a.unit or "")


def cmd_sym(a):
    c = con(); c.execute("INSERT INTO symptoms(ts,text,sev) VALUES(?,?,?)", (int(time.time()), a.text, a.sev))
    c.commit(); print("symptom logged:", a.text, a.sev)


def cmd_med(a):
    c = con(); c.execute("INSERT INTO meds(name,dose,refill) VALUES(?,?,?)", (a.name, a.dose or "", a.refill or ""))
    c.commit(); print("med:", a.name, a.refill or "")


def cmd_trend(a):
    c = con()
    if a.name:
        rows = c.execute("SELECT ts, value, unit FROM metrics WHERE name=? ORDER BY ts", (a.name,)).fetchall()
    else:
        rows = c.execute("SELECT ts, name, value, unit FROM metrics ORDER BY id DESC LIMIT 20").fetchall()
    for r in rows[-20:]:
        print(r)


def cmd_check(a):
    c = con(); today = datetime.now(ICT).strftime("%Y-%m-%d")
    rows = c.execute("SELECT id,name,dose,refill FROM meds WHERE active=1 AND refill<>'' AND refill<=? AND notified=0", (today,)).fetchall()
    if not rows: print("silent: no health reminders"); return 0
    for r in rows:
        msg = f"💊 refill due: {r[1]} ({r[2]}) — {r[3]}"
        print(msg)
        if not a.dry:
            sys.path.insert(0, str(SH / "bin"))
            try:
                import notify_router
                notify_router.send("P1", "health_log", msg)
                c.execute("UPDATE meds SET notified=1 WHERE id=?", (r[0],))
            except Exception as e:
                print("router err", e)
    c.commit(); return 0


def main(argv):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("metric"); p.add_argument("name"); p.add_argument("value", type=float); p.add_argument("--unit"); p.add_argument("--kind", default="lab"); p.add_argument("--note"); p.set_defaults(fn=cmd_metric)
    p = sub.add_parser("sym"); p.add_argument("text"); p.add_argument("--sev", type=int, default=0); p.set_defaults(fn=cmd_sym)
    p = sub.add_parser("med"); p.add_argument("name"); p.add_argument("--dose"); p.add_argument("--refill"); p.set_defaults(fn=cmd_med)
    p = sub.add_parser("trend"); p.add_argument("name", nargs="?"); p.set_defaults(fn=cmd_trend)
    p = sub.add_parser("check"); p.add_argument("--dry", action="store_true"); p.set_defaults(fn=cmd_check)
    a = ap.parse_args(argv)
    if not getattr(a, "fn", None): ap.print_help(); return 0
    a.fn(a); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
