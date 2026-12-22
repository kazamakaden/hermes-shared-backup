#!/usr/bin/env python3
"""tasks.py — คิวงานหลายขั้นแบบ checkpoint (SQLite growth/tasks.db)
usage:
  tasks.py add "เป้าหมาย" "ขั้น 1" ["ขั้น 2" ...]
  tasks.py list
  tasks.py show ID
  tasks.py worker [--dry]     ← รัน 1 ขั้นของงานแรกที่ค้างอยู่ (ให้ cron เรียกทุก 5 นาที)
  tasks.py reset ID | done ID | del ID"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import json, os, pathlib, sqlite3, subprocess, sys, time
from datetime import datetime, timezone, timedelta

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "tasks.db"
ART = SH / "tasks"
ENVF = pathlib.Path("/root/.hermes/.env")
GEM = str(SH / "bin" / "gemini.py")
TZ = timezone(timedelta(hours=7))
CH = os.environ.get("TASK_ALERT_CHANNEL", "1571003475179868270")


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def conn():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, goal TEXT, steps TEXT, current INTEGER DEFAULT 0, "
              "state_summary TEXT DEFAULT '', status TEXT DEFAULT 'queued', attempts INTEGER DEFAULT 0, "
              "created INTEGER, updated INTEGER)")
    return c


def notify(msg):
    try:
        import requests
        requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
    except Exception:
        pass


def call_engine(prompt):
    p = subprocess.run(["python3", GEM, "text", prompt], capture_output=True, text=True, timeout=240)
    out = (p.stdout or "").strip()
    if p.returncode != 0 or not out:
        raise RuntimeError((p.stderr or out or "empty")[:300])
    return out


def cmd_worker(dry=False):
    c = conn()
    row = c.execute("SELECT id,goal,steps,current,state_summary,attempts FROM tasks WHERE status IN ('queued','running') "
                    "ORDER BY id LIMIT 1").fetchone()
    if not row:
        print("idle: no pending tasks"); return 0
    tid, goal, steps_j, cur, summ, att = row
    steps = json.loads(steps_j)
    if cur >= len(steps):
        c.execute("UPDATE tasks SET status='done', updated=? WHERE id=?", (int(time.time()), tid)); c.commit()
        print("task", tid, "already at end -> done")
        return 0
    prompt = (f"งาน: {goal}\nความคืบหน้าจนถึงตอนนี้:\n{summ or '(ยังไม่มี)'}\n\n"
              f"ขั้นตอนที่ {cur + 1}/{len(steps)}: {steps[cur]}\n"
              "เขียนผลลัพธ์ของขั้นตอนนี้เลย (ภาษาไทย กระชับ ไม่เกิน 15 บรรทัด ห้ามใส่คำนำ)")
    try:
        mem = subprocess.run(["python3", str(SH / "bin" / "memory.py"), "context"], capture_output=True, text=True, timeout=15).stdout.strip()
        if mem: prompt = mem + "\n\n" + prompt
    except Exception:
        pass
    if dry:
        print("DRY task", tid, "step", cur + 1, "prompt:", prompt[:200]); return 0
    try:
        out = call_engine(prompt)
    except Exception as e:
        att += 1
        st = "paused" if att >= 2 else "running"
        c.execute("UPDATE tasks SET attempts=?,status=?,updated=? WHERE id=?", (att, st, int(time.time()), tid)); c.commit()
        print(f"task {tid} step {cur+1} FAILED ({e}) attempts={att} -> {st}")
        if st == "paused":
            b = ART / f"task_{tid}_bundle.md"
            b.parent.mkdir(parents=True, exist_ok=True)
            b.write_text(f"# Task {tid} paused (escalation bundle)\n\nGoal: {goal}\n\nSteps:\n"
                         + "\n".join(f"{i + 1}. {s}" for i, s in enumerate(steps))
                         + f"\n\nCurrent: {cur + 1}/{len(steps)}\n\nSummary:\n{summ}\n\nLast error: {e}\n",
                         encoding="utf-8")
            notify(f"⏸ task #{tid} หยุดรอ (ล้ม 2 ครั้ง) — {goal[:80]}\n"
                   f"bundle: {b}\n→ ส่งให้ GPT-6.3 Astra เอง หรือ `tasks.py reset {tid}` เพื่อลองใหม่")
        return 1
    d = ART / f"task_{tid}"; d.mkdir(parents=True, exist_ok=True)
    (d / f"step_{cur + 1}.md").write_text(out, encoding="utf-8")
    summ2 = (summ + f"\n\n--- ขั้น {cur + 1}: {steps[cur][:80]}\n" + out[:1200]).strip()[-4000:]
    nxt = cur + 1
    done = nxt >= len(steps)
    c.execute("UPDATE tasks SET current=?,state_summary=?,attempts=0,status=?,updated=? WHERE id=?",
              (nxt, summ2, "done" if done else "running", int(time.time()), tid)); c.commit()
    print(f"task {tid} step {cur+1}/{len(steps)} ok ({len(out)} chars) -> {'done' if done else 'running'}")
    if done:
        notify(f"✅ task #{tid} เสร็จ: {goal[:100]}\nไฟล์: {d}/step_*.md")
    return 0


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return 0
    cmd = a[0]; c = conn()
    if cmd == "add":
        goal, steps = a[1], a[2:]
        if not steps: print("ต้องมีอย่างน้อย 1 ขั้น"); return 1
        cur = c.execute("INSERT INTO tasks(goal,steps,created,updated) VALUES(?,?,?,?)",
                        (goal, json.dumps(steps, ensure_ascii=False), int(time.time()), int(time.time())))
        c.commit(); print("added task", cur.lastrowid, "steps", len(steps))
        heavy = any(k in (goal + " " + " ".join(steps)).lower()
                    for k in ("วิดีโอ", "video", "ทั้งโปรเจกต์", "long-context", "long context"))
        if heavy:
            c.execute("UPDATE tasks SET status='paused' WHERE id=?", (cur.lastrowid,)); c.commit()
            print("heavy -> paused (escalate: ควรส่ง GPT-6.3 Astra / ทำมือ)")
    elif cmd == "list":
        rows = c.execute("SELECT id,goal,current,steps,status,attempts,updated FROM tasks ORDER BY id DESC LIMIT 20").fetchall()
        for r in rows:
            n = len(json.loads(r[3]))
            print(f"#{r[0]} [{r[4]}] {r[2]}/{n} ({r[5]} fails) {r[1][:60]}")
        if not rows: print("no tasks")
    elif cmd == "show":
        r = c.execute("SELECT id,goal,steps,current,state_summary,status,attempts FROM tasks WHERE id=?", (int(a[1]),)).fetchone()
        if not r: print("not found"); return 1
        print(json.dumps({"id": r[0], "goal": r[1], "steps": json.loads(r[2]), "current": r[3],
                          "status": r[5], "attempts": r[6], "summary_tail": r[4][-500:]}, ensure_ascii=False, indent=1))
    elif cmd == "worker":
        return cmd_worker("--dry" in a)
    elif cmd == "reset":
        c.execute("UPDATE tasks SET status='queued',attempts=0,updated=? WHERE id=?", (int(time.time()), int(a[1]))); c.commit(); print("reset", a[1])
    elif cmd == "done":
        c.execute("UPDATE tasks SET status='done',updated=? WHERE id=?", (int(time.time()), int(a[1]))); c.commit(); print("done", a[1])
    elif cmd == "del":
        c.execute("DELETE FROM tasks WHERE id=?", (int(a[1]),)); c.commit(); print("deleted", a[1])
    else:
        print("unknown cmd"); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
