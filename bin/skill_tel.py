#!/usr/bin/env python3
"""skill_tel.py — skill usage telemetry from Hermes state.db (30-day window).

Usage: skill_tel.py ingest [--days 30]   -> growth/skill_usage.db (table events)
       skill_tel.py report [--days 30]   -> used / zero-hit skills
"""
import argparse, json, pathlib, sqlite3, sys, time

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
STATE = pathlib.Path("/root/.hermes/state.db")
DB = SH / "growth" / "skill_usage.db"
SUPER = pathlib.Path("/root/.hermes/plugins/superpowers/skills")


def norm(name):
    return name.split(":")[-1].strip().lower()


def con():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=5)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("CREATE TABLE IF NOT EXISTS events(ts REAL, skill TEXT, msg_id INTEGER, UNIQUE(msg_id, skill))")
    return c


def ingest(days=30):
    c = con()
    since = time.time() - days * 86400
    st = sqlite3.connect(f"file:{STATE}?mode=ro", uri=True)
    rows = st.execute("SELECT id, timestamp, content FROM messages WHERE tool_name='skill_view' AND timestamp>=?",
                      (since,)).fetchall()
    new = 0
    for mid, ts, content in rows:
        try:
            name = json.loads(content).get("name") or ""
        except Exception:
            name = ""
        if name:
            cur = c.execute("INSERT OR IGNORE INTO events(ts, skill, msg_id) VALUES(?,?,?)", (ts, name, mid))
            new += cur.rowcount
    c.commit()
    total = c.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    print(f"ingested events from {len(rows)} skill_view messages · new {new} · total {total}")


def known():
    out = set()
    base = pathlib.Path("/root/.hermes/skills")
    if base.exists():
        for f in base.rglob("SKILL.md"):
            out.add(norm(f.parent.name))
    if SUPER.exists():
        for f in SUPER.rglob("SKILL.md"):
            out.add(norm(f.parent.name))
    return out


def report(days=30):
    c = con()
    since = time.time() - days * 86400
    used = {}
    for sk, n in c.execute("SELECT skill, COUNT(*) FROM events WHERE ts>=? GROUP BY skill", (since,)):
        k = norm(sk); used[k] = used.get(k, 0) + n
    allsk = known()
    zero = sorted(s for s in allsk if s not in used)
    print(f"skill_usage last {days}d: used {len(used)} · known {len(allsk)} · zero-hit {len(zero)}")
    for k, v in sorted(used.items(), key=lambda x: -x[1])[:15]:
        print(f"  {k}: {v}")
    if zero:
        print("zero-hit:", ", ".join(zero[:40]) + (" ..." if len(zero) > 40 else ""))
    return 0


def main(argv):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    for name in ("ingest", "report"):
        p = sub.add_parser(name); p.add_argument("--days", type=int, default=30)
    a = ap.parse_args(argv)
    if a.cmd == "ingest": ingest(a.days); return 0
    if a.cmd == "report": return report(a.days)
    ap.print_help(); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
