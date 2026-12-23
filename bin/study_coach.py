#!/usr/bin/env python3
"""study_coach.py — multi-topic spaced-repetition study cards (1d -> 3d -> 7d -> 14d -> 30d).

usage:
  study_coach.py add TOPIC "question" "answer"
  study_coach.py from-text FILE --topic TOPIC     (lines: Q: ... / A: ...)
  study_coach.py quiz [--n 5] [--topic T]         (print due questions)
  study_coach.py grade ID good|bad
  study_coach.py daily                            (pick 2 due, send via notify_router, cron 08:30 ICT)
  study_coach.py stats
"""
import argparse, pathlib, re, sqlite3, sys, time
from datetime import datetime, timezone, timedelta

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "study.db"
STEPS = [1, 3, 7, 14, 30]
ICT = timezone(timedelta(hours=7))


def con():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=5)
    c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA busy_timeout=5000")
    c.execute("""CREATE TABLE IF NOT EXISTS cards(id INTEGER PRIMARY KEY, topic TEXT, q TEXT, a TEXT,
                 created INTEGER, due_ts INTEGER, step INTEGER DEFAULT 0, reps INTEGER DEFAULT 0)""")
    return c


def add(c, topic, q, a):
    now = int(time.time())
    c.execute("INSERT INTO cards(topic,q,a,created,due_ts) VALUES(?,?,?,?,?)", (topic, q, a, now, now))


def cmd_add(a):
    c = con(); add(c, a.topic, a.q, a.a); c.commit(); print("card added:", a.topic)


def cmd_from_text(a):
    c = con(); text = pathlib.Path(a.file).read_text(encoding="utf-8", errors="replace")
    q = None; n = 0
    for line in text.splitlines():
        line = line.strip()
        if re.match(r"^Q\s*[:.]?\s*", line):
            q = re.sub(r"^Q\s*[:.]?\s*", "", line)
        elif re.match(r"^A\s*[:.]?\s*", line) and q:
            add(c, a.topic, q, re.sub(r"^A\s*[:.]?\s*", "", line)); q = None; n += 1
    c.commit(); print("added", n, "cards")


def cmd_quiz(a):
    c = con(); now = int(time.time())
    rows = c.execute("SELECT id, topic, q FROM cards WHERE due_ts<=? ORDER BY due_ts LIMIT ?", (now, a.n)).fetchall()
    if not rows: print("no cards due"); return 0
    for r in rows: print(f"#{r[0]} [{r[1]}] {r[2]}")
    print("\n(grade: study_coach.py grade ID good|bad — answer in DB: study_coach.py answer ID)")


def cmd_answer(a):
    c = con()
    r = c.execute("SELECT a FROM cards WHERE id=?", (a.id,)).fetchone()
    print(r[0] if r else "not found")


def cmd_grade(a):
    c = con(); now = int(time.time())
    r = c.execute("SELECT step, reps FROM cards WHERE id=?", (a.id,)).fetchone()
    if not r: print("not found"); return 0
    step, reps = r
    if a.verdict == "good":
        ivl = STEPS[min(step, len(STEPS) - 1)]
        step = min(step + 1, len(STEPS) - 1)
    else:
        step = 0
        ivl = STEPS[0]
    due = now + ivl * 86400
    c.execute("UPDATE cards SET step=?, reps=reps+1, due_ts=? WHERE id=?", (step, due, a.id))
    c.commit()
    print(f"#{a.id} {a.verdict} -> next in {ivl}d ({datetime.fromtimestamp(due, ICT).strftime('%Y-%m-%d')})")


def cmd_stats(a):
    c = con(); now = int(time.time())
    total = c.execute("SELECT COUNT(*) FROM cards").fetchone()[0]
    due = c.execute("SELECT COUNT(*) FROM cards WHERE due_ts<=?", (now,)).fetchone()[0]
    print(f"cards {total} · due {due}")
    for r in c.execute("SELECT topic, COUNT(*) FROM cards GROUP BY topic ORDER BY 2 DESC LIMIT 10"):
        print("  ", r)


def cmd_daily(a):
    c = con(); now = int(time.time())
    rows = c.execute("SELECT id, topic, q FROM cards WHERE due_ts<=? ORDER BY due_ts LIMIT 2", (now,)).fetchall()
    if not rows: print("silent: no study cards due"); return 0
    body = "📚 ทบทวนวันนี้:\n" + "\n".join(f"#{r[0]} [{r[1]}] {r[2]}" for r in rows) + "\nเฉลย: python3 bin/study_coach.py answer ID"
    print(body)
    sys.path.insert(0, str(SH / "bin"))
    try:
        import notify_router
        notify_router.send("P1", "study_coach", body)
    except Exception as e:
        print("router err", e)
    return 0


def main(argv):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("add"); p.add_argument("topic"); p.add_argument("q"); p.add_argument("a"); p.set_defaults(fn=cmd_add)
    p = sub.add_parser("from-text"); p.add_argument("file"); p.add_argument("--topic", required=True); p.set_defaults(fn=cmd_from_text)
    p = sub.add_parser("quiz"); p.add_argument("--n", type=int, default=5); p.add_argument("--topic"); p.set_defaults(fn=cmd_quiz)
    p = sub.add_parser("answer"); p.add_argument("id", type=int); p.set_defaults(fn=cmd_answer)
    p = sub.add_parser("grade"); p.add_argument("id", type=int); p.add_argument("verdict", choices=["good", "bad"]); p.set_defaults(fn=cmd_grade)
    p = sub.add_parser("stats"); p.set_defaults(fn=cmd_stats)
    p = sub.add_parser("daily"); p.set_defaults(fn=cmd_daily)
    a = ap.parse_args(argv)
    if not getattr(a, "fn", None): ap.print_help(); return 0
    a.fn(a); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
