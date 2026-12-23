#!/usr/bin/env python3
"""bill_watch.py — weekly audit of recurring charges in money.db: price creep + duplicate charge.

usage: bill_watch.py check [--dry] [--pct 5]   (flag latest amount > median*1.05 or dup within 7d)
"""
import argparse, pathlib, sqlite3, statistics, sys, time
from datetime import datetime, timezone, timedelta

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "money.db"
ICT = timezone(timedelta(hours=15 - 8))  # UTC+7


def main(argv):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("check"); p.add_argument("--dry", action="store_true"); p.add_argument("--pct", type=float, default=5.0); p.set_defaults(fn=None)
    a = ap.parse_args(argv)
    pct = getattr(a, "pct", 5.0)
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    rows = c.execute("SELECT ts, amount, direction, ref, note FROM txns WHERE direction='out' ORDER BY ts").fetchall()
    alarms = []
    by = {}
    for ts, amt, d, ref, note in rows:
        key = (ref or note or "").strip().lower()
        if not key: continue
        by.setdefault(key, []).append((ts, amt))
    for k, v in by.items():
        if len(v) < 2: continue
        amts = [x[1] for x in v]
        last_ts, last_amt = v[-1]
        med = statistics.median(amts[:-1])
        if med > 0 and last_amt > med * (1 + pct / 100.0):
            alarms.append(f"📈 price creep: '{k}' {med:.0f} → {last_amt:.0f} (+{(last_amt/med-1)*100:.0f}%)")
    for i in range(1, len(rows)):
        t1, a1, _, r1, n1 = rows[i - 1]; t2, a2, _, r2, n2 = rows[i]
        if a1 == a2 and (r1 or n1) == (r2 or n2) and (t2 - t1) < 7 * 86400:
            alarms.append(f"👥 possible duplicate: {a1:.0f} '{r1 or n1}' {t1} & {t2}")
    if not alarms:
        print("silent: no bill drift"); return 0
    for m in alarms: print(m)
    if not a.dry:
        sys.path.insert(0, str(SH / "bin"))
        try:
            import notify_router
            notify_router.send("P2", "bill_watch", "🧾 bill_watch:\n" + "\n".join(alarms[:10]))
        except Exception as e:
            print("router err", e)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
