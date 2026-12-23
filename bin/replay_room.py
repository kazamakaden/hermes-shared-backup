#!/usr/bin/env python3
"""replay_room.py — Bot-to-Bot v2 replay lab: compare an old debate with a re-run under new settings.

usage: replay_room.py list
       replay_room.py show TOPIC
       replay_room.py replay TOPIC [--rounds N] [--budget B] [--dry]
"""
import argparse, pathlib, sqlite3, subprocess, sys, time

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "bot_room.db"
OUT = SH / "out"


def q(db, sql, args=()):
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    return c.execute(sql, args).fetchall()


def stats(topic):
    r = q(DB, "SELECT COUNT(*), COALESCE(SUM(usd),0) FROM transcripts WHERE topic=?", (topic,))
    n_turns = r[0][0] if r else 0
    try:
        rounds = q(DB, "SELECT rounds FROM boards WHERE topic=?", (topic,))[0][0]
    except Exception:
        rounds = "?"
    try:
        cost = q(SH / "growth" / "cost.db", "SELECT COALESCE(SUM(usd),0) FROM calls WHERE script LIKE 'bot_room%'")[0][0]
    except Exception:
        cost = 0.0
    return {"turns": n_turns, "rounds": rounds, "cost_all_botroom_usd": round(cost, 5)}


def cmd_list(a):
    for r in q(DB, "SELECT topic, substr(goal,1,70), rounds, status FROM boards ORDER BY created DESC"):
        n = q(DB, "SELECT COUNT(*) FROM transcripts WHERE topic=?", (r[0],))[0][0]
        print(f"{r[0]} | turns {n} | rounds {r[2]} | {r[3]} | {r[1]}")


def cmd_show(a):
    row = q(DB, "SELECT goal, facts, rejected, draft, rounds, status FROM boards WHERE topic=?", (a.topic,))
    if not row:
        print("topic not found"); return 1
    print("goal:", row[0][0]); print("rounds:", row[0][4], "status:", row[0][5])
    for r in q(DB, "SELECT name, substr(text,1,220) FROM transcripts WHERE topic=? ORDER BY id LIMIT 20", (a.topic,)):
        print(f"  [{r[0]}] {r[1]}")
    print("stats:", stats(a.topic))
    return 0


def cmd_replay(a):
    row = q(DB, "SELECT goal FROM boards WHERE topic=?", (a.topic,))
    if not row:
        print("topic not found"); return 1
    goal = row[0][0]
    old = stats(a.topic)
    before = q(DB, "SELECT MAX(id) FROM boards")[0][0] or 0
    cmd = [sys.executable, str(SH / "bin" / "bot_room_v2.py"), goal, "--no-post"]
    if a.rounds: cmd += ["--rounds", str(a.rounds)]
    if a.budget: cmd += ["--budget", str(a.budget)]
    print("RUN:", " ".join(cmd[:3]), "...")
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    dt = time.time() - t0
    tail = "\n".join((r.stdout or "").splitlines()[-6:])
    newrow = q(DB, "SELECT topic FROM boards WHERE id>? ORDER BY id DESC LIMIT 1", (before,))
    new_topic = newrow[0][0] if newrow else None
    new = stats(new_topic) if new_topic else {"turns": 0, "rounds": 0, "cost_all_botroom_usd": 0}
    md = f"""# Replay lab — old vs new

| metric | old ({a.topic}) | new ({new_topic or '-'}) |
|---|---|---|
| rounds | {old['rounds']} | {new['rounds']} |
| turns | {old['turns']} | {new['turns']} |
| bot_room cost (all, USD) | {old['cost_all_botroom_usd']} | {new['cost_all_botroom_usd']} |
| wall time (s) | - | {dt:.1f} |

## new run output tail
```
{tail}
```
"""
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"replay_{a.topic}_{int(time.time())}.md"
    p.write_text(md)
    print(md); print("WROTE", p)
    return 0


def main(argv):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("list").set_defaults(fn=cmd_list)
    p = sub.add_parser("show"); p.add_argument("topic"); p.set_defaults(fn=cmd_show)
    p = sub.add_parser("replay"); p.add_argument("topic"); p.add_argument("--rounds", type=int); p.add_argument("--budget", type=float); p.add_argument("--dry", action="store_true"); p.set_defaults(fn=cmd_replay)
    a = ap.parse_args(argv)
    if not getattr(a, "fn", None): ap.print_help(); return 0
    return a.fn(a) or 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
