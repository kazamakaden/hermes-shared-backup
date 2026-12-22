#!/usr/bin/env python3
"""cisco_coach.py — โจทย์ CCNA + spaced repetition (1d → 3d → 7d → 14d)
usage: cisco_coach.py new [topic] · quiz · daily · answer QID TEXT · stats"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import pathlib, random, sqlite3, time

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "cisco.db"
ENVF = pathlib.Path("/root/.hermes/.env")
CH = os.environ.get("CISCO_CHANNEL", "1571003475179868270")
SEED = [
    ("vlan", "สวิตช์พอร์ต Gi0/1 ต้องอยู่ VLAN 20 — คำสั่งโหมด config คืออะไร?", "switchport access vlan 20"),
    ("stp", "คำสั่งดูว่าใครเป็น root bridge ของ STP คือ?", "show spanning-tree"),
    ("ospf", "คำสั่งดู OSPF neighbor คือ?", "show ip ospf neighbor"),
    ("acl", "ACL มาตรฐานหมายเลขช่วงไหน?", "1-99"),
    ("nat", "คำสั่งดู NAT translation คือ?", "show ip nat translations"),
    ("trunk", "คำสั่งตั้งพอร์ตเป็น trunk (802.1Q) คือ?", "switchport mode trunk"),
    ("subnet", "/26 มี host ใช้ได้กี่ตัว?", "62"),
    ("vlan", "คำสั่งดู VLAN ทั้งหมดในสวิตช์คือ?", "show vlan brief"),
    ("ospf", "คำสั่งประกาศ network ใน OSPF คือ?", "network"),
    ("acl", "คำสั่ง ACL ขยายเพื่อบล็อกเฉพาะ TCP คือ?", "permit tcp"),
]
NEXT = {0: 1, 1: 3, 3: 7, 7: 14, 14: 14}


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
    c.execute("CREATE TABLE IF NOT EXISTS q(id INTEGER PRIMARY KEY, topic TEXT, question TEXT, answer TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY, qid INTEGER, ok INTEGER, ts REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS srs(qid INTEGER PRIMARY KEY, due INTEGER DEFAULT 0, interval INTEGER DEFAULT 0, last_ok INTEGER)")
    if not c.execute("SELECT count(*) FROM q").fetchone()[0]:
        c.executemany("INSERT INTO q(topic,question,answer) VALUES(?,?,?)", SEED)
        c.commit()
    return c


def pick(c):
    now = int(time.time())
    due = c.execute("SELECT q.id,q.topic,q.question FROM q JOIN srs s ON s.qid=q.id WHERE s.due<=? ORDER BY s.due LIMIT 8", (now,)).fetchall()
    if not due:
        due = c.execute("SELECT q.id,q.topic,q.question FROM q LEFT JOIN attempts a ON a.qid=q.id GROUP BY q.id ORDER BY count(a.id) LIMIT 5").fetchall()
    if not due: due = c.execute("SELECT id,topic,question FROM q LIMIT 5").fetchall()
    missed = [r for r in due if c.execute("SELECT last_ok FROM srs WHERE qid=?", (r[0],)).fetchone() in [None, (0,)]]
    pool = missed if (missed and random.random() < 0.7) else due
    return random.choice(pool)


def post(msg):
    try:
        import requests
        requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
    except Exception:
        pass


def main():
    a, c = sys.argv[1:], conn()
    cmd = a[0] if a else "usage"
    if cmd == "new":
        rows = c.execute("SELECT id,topic,question FROM q" + (" WHERE topic=?" if len(a) > 1 else ""),
                         (a[1],) if len(a) > 1 else ()).fetchall()
        if not rows:
            print("ไม่พบหัวข้อนี้ (มี: " + ", ".join(sorted({r[1] for r in c.execute("SELECT topic FROM q")})) + ")")
            return 1
        q = random.choice(rows)
        print(f"Q#{q[0]} [{q[1]}] {q[2]}")
    elif cmd in ("quiz", "daily"):
        q = pick(c)
        msg = f"🎓 **CCNA** Q#{q[0]} [{q[1]}]\n{q[2]}\nตอบ: `cisco_coach.py answer {q[0]} <คำตอบ>`"
        print(msg.replace("**", ""))
        if cmd == "daily": post(msg)
    elif cmd == "answer" and len(a) >= 3:
        qid, txt = int(a[1]), " ".join(a[2:]).lower()
        r = c.execute("SELECT question,answer FROM q WHERE id=?", (qid,)).fetchone()
        if not r: print("ไม่พบ Q#", qid); return 1
        keys = [k.strip().lower() for k in r[1].split(",") if k.strip()]
        ok = 1 if all(k in txt or k in txt.replace(" ", "") for k in keys) else 0
        now = int(time.time())
        c.execute("INSERT INTO attempts(qid,ok,ts) VALUES(?,?,?)", (qid, ok, now))
        row = c.execute("SELECT interval FROM srs WHERE qid=?", (qid,)).fetchone()
        prev_iv = row[0] if row else 0
        iv = NEXT.get(prev_iv, 14) if ok else 1
        c.execute("INSERT INTO srs(qid,due,interval,last_ok) VALUES(?,?,?,?) ON CONFLICT(qid) DO UPDATE SET "
                  "due=excluded.due, interval=excluded.interval, last_ok=excluded.last_ok",
                  (qid, now + iv * 86400, iv, ok))
        c.commit()
        print(("PASS ✓" if ok else "FAIL ✗") + f" Q#{qid} — เฉลย: {r[1]} · ครั้งหน้าใน {iv} วัน")
    elif cmd == "stats":
        tot, good = c.execute("SELECT count(*),coalesce(sum(ok),0) FROM attempts").fetchone()
        print(f"attempts={tot} ถูก={good} " + (f"({good*100//tot}%)" if tot else ""))
        for t, n, g in c.execute("SELECT q.topic,count(*),sum(a.ok) FROM attempts a JOIN q ON q.id=a.qid GROUP BY q.topic"):
            print(f"  {t}: {g}/{n}")
        due = c.execute("SELECT count(*) FROM srs WHERE due<=?", (int(time.time()),)).fetchone()[0]
        print("due ตอนนี้:", due)
    else:
        print("usage: cisco_coach.py new [topic] | quiz | daily | answer QID TEXT | stats")
    return 0


if __name__ == "__main__":
    sys.exit(main())
