#!/usr/bin/env python3
"""decision_ledger.py — decision journal + calibration loop.

usage:
  decision_ledger.py add "choice" --reason "..." --predict "..." --conf 70 --review YYYY-MM-DD
  decision_ledger.py list
  decision_ledger.py review ID hit|miss|partial [--note "..."]
  decision_ledger.py due [--dry]        (alert due reviews via notify_router)
  decision_ledger.py stats              (calibration: avg confidence vs hit rate)
"""
import argparse, pathlib, sqlite3, sys, time
from datetime import datetime, timezone, timedelta

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "decisions.db"
ICT = timezone(timedelta(hours=7))


def con():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=5)
    c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA busy_timeout=5000")
    c.execute("""CREATE TABLE IF NOT EXISTS decisions(id INTEGER PRIMARY KEY, ts INTEGER, choice TEXT,
                 reason TEXT DEFAULT '', predict TEXT DEFAULT '', conf INTEGER DEFAULT 50,
                 review TEXT DEFAULT '', outcome TEXT DEFAULT '', note TEXT DEFAULT '', reviewed_ts INTEGER DEFAULT 0)""")
    return c


def cmd_add(a):
    c = con()
    c.execute("INSERT INTO decisions(ts,choice,reason,predict,conf,review) VALUES(?,?,?,?,?,?)",
              (int(time.time()), a.choice, a.reason or "", a.predict or "", a.conf, a.review or ""))
    c.commit(); print("decision saved #", c.execute("SELECT last_insert_rowid()").fetchone()[0])


def cmd_list(a):
    c = con()
    for r in c.execute("SELECT id,choice,conf,review,outcome FROM decisions ORDER BY id DESC LIMIT 30"):
        print(f"#{r[0]} [{r[2]}%] due {r[3] or '-'} · {r[4] or 'pending'} · {r[1][:70]}")


def cmd_review(a):
    c = con()
    c.execute("UPDATE decisions SET outcome=?, note=?, reviewed_ts=? WHERE id=?",
              (a.outcome, a.note or "", int(time.time()), a.id))
    c.commit(); print("reviewed", a.id, a.outcome)


def cmd_due(a):
    c = con(); today = datetime.now(ICT).strftime("%Y-%m-%d")
    rows = c.execute("SELECT id,choice,conf,review FROM decisions WHERE outcome='' AND review<>'' AND review<=?", (today,)).fetchall()
    if not rows: print("silent: no decisions due"); return 0
    for r in rows:
        msg = f"🧭 decision review due #{r[0]} [{r[2]}%] {r[1][:80]} — outcome? (decision_ledger.py review {r[0]} hit|miss|partial)"
        print(msg)
        if not a.dry:
            sys.path.insert(0, str(SH / "bin"))
            try:
                import notify_router
                notify_router.send("P1", "decision_ledger", msg)
            except Exception as e:
                print("router err", e)
    return 0


def cmd_stats(a):
    c = con()
    tot = c.execute("SELECT COUNT(*) FROM decisions").fetchone()[0]
    rev = c.execute("SELECT COUNT(*) FROM decisions WHERE outcome<>''").fetchone()[0]
    hit = c.execute("SELECT COUNT(*) FROM decisions WHERE outcome='hit'").fetchone()[0]
    av = c.execute("SELECT AVG(conf) FROM decisions WHERE outcome<>''").fetchone()[0]
    print(f"decisions {tot} · reviewed {rev} · hit {hit}" + (f" · avg confidence {av:.0f}% vs hit rate {100*hit/rev:.0f}%" if rev else ""))


def main(argv):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("add"); p.add_argument("choice"); p.add_argument("--reason"); p.add_argument("--predict"); p.add_argument("--conf", type=int, default=50); p.add_argument("--review"); p.set_defaults(fn=cmd_add)
    p = sub.add_parser("list"); p.set_defaults(fn=cmd_list)
    p = sub.add_parser("review"); p.add_argument("id", type=int); p.add_argument("outcome", choices=["hit", "miss", "partial"]); p.add_argument("--note"); p.set_defaults(fn=cmd_review)
    p = sub.add_parser("due"); p.add_argument("--dry", action="store_true"); p.set_defaults(fn=cmd_due)
    p = sub.add_parser("stats"); p.set_defaults(fn=cmd_stats)
    a = ap.parse_args(argv)
    if not getattr(a, "fn", None): ap.print_help(); return 0
    a.fn(a); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
