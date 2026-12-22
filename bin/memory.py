#!/usr/bin/env python3
"""memory.py — ความจำระยะยาว (person/project/decision/rule) · SQLite growth/memory.db
usage: memory.py add KIND "ข้อความ" [--tags a,b]
       memory.py search "คำ" [--n 5]
       memory.py context [--n 5]   (บล็อกสั้น ≤300 tok สำหรับใส่ prompt)
       memory.py list [KIND] · memory.py del ID"""
import os, pathlib, sqlite3, sys, time
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "memory.db"
KINDS = ("person", "project", "decision", "rule")


def conn():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS memories(id INTEGER PRIMARY KEY, kind TEXT, text TEXT, "
              "tags TEXT DEFAULT '', created INTEGER, updated INTEGER)")
    return c


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return 1
    c = conn(); cmd = a[0]
    if cmd == "add":
        if len(a) < 3 or a[1] not in KINDS:
            print("usage: memory.py add person|project|decision|rule \"text\" [--tags a,b]"); return 1
        tags = a[a.index("--tags") + 1] if "--tags" in a else ""
        text = " ".join(x for x in a[2:] if not x.startswith("--") and x != tags)
        now = int(time.time())
        cur = c.execute("INSERT INTO memories(kind,text,tags,created,updated) VALUES(?,?,?,?,?)",
                        (a[1], text, tags, now, now)); c.commit()
        print("added", cur.lastrowid, a[1])
    elif cmd == "search":
        q = " ".join(a[1:]).strip().strip('"')
        n = 5
        rows = c.execute("SELECT id,kind,text FROM memories WHERE text LIKE ? OR tags LIKE ? ORDER BY updated DESC LIMIT ?",
                         (f"%{q}%", f"%{q}%", n)).fetchall()
        print(f"hits {len(rows)}")
        for i, k, t in rows: print(f"  #{i} [{k}] {t[:120]}")
    elif cmd == "context":
        n = int(a[a.index("--n") + 1]) if "--n" in a else 5
        rows = c.execute("SELECT kind,text FROM memories WHERE kind='rule' ORDER BY updated DESC LIMIT ?", (n,)).fetchall()
        if len(rows) < n:
            rows += c.execute("SELECT kind,text FROM memories WHERE kind!='rule' ORDER BY updated DESC LIMIT ?", (n - len(rows),)).fetchall()
        if not rows: return 0
        out = "=== MEMORY (ความจำระยะยาว) ===\n" + "\n".join(f"- [{k}] {t[:160]}" for k, t in rows)
        print(out[:1200])
    elif cmd == "list":
        q = "SELECT id,kind,text FROM memories" + (" WHERE kind=?" if len(a) > 1 else "") + " ORDER BY updated DESC LIMIT 30"
        for i, k, t in c.execute(q, (a[1],) if len(a) > 1 else ()): print(f"#{i} [{k}] {t[:110]}")
    elif cmd == "del":
        c.execute("DELETE FROM memories WHERE id=?", (int(a[1]),)); c.commit(); print("deleted", a[1])
    else:
        print("unknown cmd"); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
