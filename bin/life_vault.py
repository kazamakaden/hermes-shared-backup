#!/usr/bin/env python3
"""life_vault.py — trials, warranties/assets, renewals with 30/7/1-day alerts.

usage:
  life_vault.py trial NAME DAYS            (free trial ending in DAYS days)
  life_vault.py asset ITEM [--serial S] [--shop X] [--price N] [--warranty YYYY-MM-DD]
  life_vault.py renewal NAME YYYY-MM-DD
  life_vault.py list
  life_vault.py check [--dry]
"""
import argparse, pathlib, sqlite3, sys, time
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "life_vault.db"
ICT = timezone(timedelta(hours=7))


def con():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=5)
    c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA busy_timeout=5000")
    c.execute("""CREATE TABLE IF NOT EXISTS trials(id INTEGER PRIMARY KEY, name TEXT, end_ts INTEGER,
                 n5 INTEGER DEFAULT 0, n1 INTEGER DEFAULT 0, created INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS assets(id INTEGER PRIMARY KEY, item TEXT, serial TEXT DEFAULT '',
                 shop TEXT DEFAULT '', price REAL DEFAULT 0, warranty_until TEXT DEFAULT '', created INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS renewals(id INTEGER PRIMARY KEY, name TEXT, due TEXT,
                 n30 INTEGER DEFAULT 0, n7 INTEGER DEFAULT 0, n1 INTEGER DEFAULT 0, created INTEGER)""")
    return c


def cmd_trial(a):
    c = con(); end = int(time.time()) + a.days * 86400
    c.execute("INSERT INTO trials(name,end_ts,created) VALUES(?,?,?)", (a.name, end, int(time.time())))
    c.commit(); print("trial:", a.name, "->", datetime.fromtimestamp(end, ICT).strftime("%Y-%m-%d"))


def cmd_asset(a):
    c = con()
    c.execute("INSERT INTO assets(item,serial,shop,price,warranty_until,created) VALUES(?,?,?,?,?,?)",
              (a.item, a.serial or "", a.shop or "", a.price or 0, a.warranty or "", int(time.time())))
    c.commit(); print("asset:", a.item, "warranty:", a.warranty or "-")


def cmd_renewal(a):
    c = con()
    c.execute("INSERT INTO renewals(name,due,created) VALUES(?,?,?)", (a.name, a.due, int(time.time())))
    c.commit(); print("renewal:", a.name, a.due)


def cmd_list(a):
    c = con()
    print("trials:")
    for r in c.execute("SELECT id,name,end_ts,n5,n1 FROM trials ORDER BY end_ts"): print(" ", r, datetime.fromtimestamp(r[2], ICT).strftime("%Y-%m-%d"))
    print("assets:")
    for r in c.execute("SELECT id,item,serial,shop,price,warranty_until FROM assets"): print(" ", r)
    print("renewals:")
    for r in c.execute("SELECT id,name,due,n30,n7,n1 FROM renewals ORDER BY due"): print(" ", r)


def cmd_check(a):
    c = con(); today = datetime.now(ICT).date(); now = int(time.time())
    alerts = []
    for tid, name, end_ts, n5, n1 in c.execute("SELECT id,name,end_ts,n5,n1 FROM trials").fetchall():
        left = int((end_ts - now) // 86400)
        if 0 < left <= 5 and not n5:
            alerts.append(("P1", f"⚠️ trial near end: {name} ends in {left}d ({datetime.fromtimestamp(end_ts, ICT).strftime('%Y-%m-%d')})"))
            c.execute("UPDATE trials SET n5=1 WHERE id=?", (tid,))
        if 0 < left <= 1 and not n1:
            alerts.append(("P0", f"⚠️ trial ends in <{left + 1}d: {name} — cancel or it auto-bills"))
            c.execute("UPDATE trials SET n1=1 WHERE id=?", (tid,))
    for rid, name, due, n30, n7, n1 in c.execute("SELECT id,name,due,n30,n7,n1 FROM renewals").fetchall():
        try: d = datetime.strptime(due, "%Y-%m-%d").date()
        except ValueError: continue
        left = (d - today).days
        if left <= 30 and not n30: alerts.append(("P1", f"🔁 renewal in {left}d: {name} ({due})")); c.execute("UPDATE renewals SET n30=1 WHERE id=?", (rid,))
        if left <= 7 and not n7: alerts.append(("P1", f"🔁 renewal in {left}d: {name} ({due})")); c.execute("UPDATE renewals SET n7=1 WHERE id=?", (rid,))
        if left <= 1 and not n1: alerts.append(("P0", f"🔁 renewal due: {name} ({due})")); c.execute("UPDATE renewals SET n1=1 WHERE id=?", (rid,))
    for at in c.execute("SELECT item, warranty_until FROM assets WHERE warranty_until<>''").fetchall():
        try: d = datetime.strptime(at[1], "%Y-%m-%d").date()
        except ValueError: continue
        if (d - today).days in (30, 7, 1):
            alerts.append(("P2", f"🛡️ warranty ends in {(d - today).days}d: {at[0]} ({at[1]})"))
    c.commit()
    if not alerts: print("silent: no life_vault alerts"); return 0
    for sev, msg in alerts: print(sev, msg)
    if a.dry: return 0
    sys.path.insert(0, str(SH / "bin"))
    try:
        import notify_router
        for sev, msg in alerts: notify_router.send(sev, "life_vault", msg)
    except Exception as e:
        print("router err", e)
    return 0


def main(argv):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("trial"); p.add_argument("name"); p.add_argument("days", type=int); p.set_defaults(fn=cmd_trial)
    p = sub.add_parser("asset"); p.add_argument("item"); p.add_argument("--serial"); p.add_argument("--shop"); p.add_argument("--price", type=float); p.add_argument("--warranty"); p.set_defaults(fn=cmd_asset)
    p = sub.add_parser("renewal"); p.add_argument("name"); p.add_argument("due"); p.set_defaults(fn=cmd_renewal)
    p = sub.add_parser("list"); p.set_defaults(fn=cmd_list)
    p = sub.add_parser("check"); p.add_argument("--dry", action="store_true"); p.set_defaults(fn=cmd_check)
    a = ap.parse_args(argv)
    if not getattr(a, "fn", None):
        ap.print_help(); return 0
    a.fn(a); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
