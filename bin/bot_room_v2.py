#!/usr/bin/env python3
"""bot_room_v2.py — #bot-team v2: blackboard + blind round + red-teamer คนละโมเดล + envelope strict
usage: bot_room_v2.py "โจทย์" [--rounds 2] [--budget 0.015] [--no-post]
board: growth/bot_room.db · log: logs/bot-team/YYYY-MM-DD.md"""
import argparse, datetime as dt, hashlib, json, os, re, subprocess, sys, time, urllib.request

SH = "/root/hermes_shared" if os.path.isdir("/root/hermes_shared/bin") else "/shared"
BIN = SH + "/bin"
STATE = "/root/.hermes/bots/bot-team.json"
LOG_DIR = SH + "/logs/bot-team"
HERMES = "/root/.local/bin/hermes"
DB = SH + "/growth/bot_room.db"
BOTS = [("coder", "Luna", "นักเขียนโค้ด/สคริปต์"), ("writer", "Geo", "นักเขียนพาดหัว/ข้อความขาย"),
        ("reviewer", "Ami", "ผู้ตรวจงาน/จับผิดตัวเลขและข้อเท็จจริง")]
ENV_KEYS = ("DELTA", "CHALLENGE", "FACT_REFS", "CONFIDENCE", "ACTION", "NEXT")


def now_ict():
    return dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=7)


def store():
    import sqlite3
    os.makedirs(SH + "/growth", exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS boards(id INTEGER PRIMARY KEY, topic TEXT UNIQUE, goal TEXT, facts TEXT DEFAULT '[]', "
              "rejected TEXT DEFAULT '[]', draft TEXT DEFAULT '', rounds INTEGER DEFAULT 0, status TEXT DEFAULT 'open', "
              "created INTEGER, updated INTEGER)")
    c.execute("CREATE TABLE IF NOT EXISTS transcripts(id INTEGER PRIMARY KEY, topic TEXT, ts INTEGER, name TEXT, text TEXT, parsed INTEGER)")
    return c


def post(username, content):
    try:
        st = json.load(open(STATE))
        body = json.dumps({"username": username, "content": content[:1900],
                           "allowed_mentions": {"parse": []}}).encode()
        req = urllib.request.Request(st["webhook_url"], data=body, method="POST",
                                     headers={"Content-Type": "application/json",
                                              "User-Agent": "DiscordBot (https://example.invalid, 1.0)"})
        urllib.request.urlopen(req, timeout=30).read()
    except Exception as e:
        print("[post fail]", e)


def logln(entry):
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(os.path.join(LOG_DIR, now_ict().strftime("%Y-%m-%d") + ".md"), "a", encoding="utf-8") as f:
        f.write(entry)


def ngrams(s, k=5):
    s = re.sub(r"\s+", "", s)
    return {s[i:i + k] for i in range(max(0, len(s) - k + 1))}


def overlap(a, b):
    A, B = ngrams(a), ngrams(b)
    return len(A & B) / len(A) if A and B else 0.0


def parse_env(text):
    d = {}
    for k in ENV_KEYS:
        m = re.search(rf"^\s*\**{k}\**\s*:\s*(.+)$", text, re.M | re.I)
        if m: d[k] = m.group(1).strip()
    return d if all(k in d for k in ENV_KEYS) else None


def ask_hermes(profile, name, role, prompt, timeout=240):
    env = os.environ.copy(); env["PATH"] = "/root/.local/bin:" + env.get("PATH", "")
    try:
        out = subprocess.run([HERMES, "-p", profile, "chat", "-q", prompt, "-Q"], capture_output=True, text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return "(timeout)"
    txt = (out.stdout or "") + "\n" + (out.stderr or "")
    lines = [l for l in txt.splitlines() if not re.match(r"^\s*(\d{4}-\d{2}-\d{2} .*(INFO|WARNING|ERROR)|session_id)", l)]
    return "\n".join(l for l in lines if l.strip()).strip()[:1500] or "(empty)"


def red_team(prompt):
    try:
        p = subprocess.run(["python3", BIN + "/gemini.py", "text", prompt], capture_output=True, text=True, timeout=240)
        t = (p.stdout or "").strip()
        if t and "cooldown" not in t.lower() and not t.startswith("gemini error"):
            return t[:1500]
    except Exception:
        pass
    # fallback: DeepSeek (คนละตระกูลจาก gpt-oss ของทีม)
    try:
        key = ""
        for l in open("/root/.hermes/.env", errors="replace"):
            if l.startswith("DEEPSEEK_API_KEY="):
                key = l.split("=", 1)[1].strip().strip('"').strip("'")
        if not key: return "(red-team unavailable)"
        body = json.dumps({"model": "deepseek-chat", "messages": [{"role": "user", "content": prompt}]})
        r = subprocess.run(["curl", "-sS", "--max-time", "120", "https://api.deepseek.com/chat/completions",
                            "-H", "Authorization: Bearer " + key, "-H", "Content-Type: application/json", "-d", body],
                           capture_output=True, text=True, timeout=150)
        d = json.loads(r.stdout)
        out = d["choices"][0]["message"]["content"].strip()
        try:
            u = d.get("usage", {})
            subprocess.run(["python3", BIN + "/cost_log.py", "log", "--script", "bot_room_v2.py", "--provider", "deepseek",
                            "--model", "deepseek-chat", "--in", str(u.get("prompt_tokens", 0)),
                            "--out", str(u.get("completion_tokens", 0)), "--ms", "0", "--status", "ok"],
                           capture_output=True, timeout=10)
        except Exception:
            pass
        return out[:1500]
    except Exception as e:
        return f"(red-team error {e})"


def base_prompt(name, role, goal, board):
    return (f"คุณคือ {name} ({role}) ในทีม Agent Ka. งาน: {goal}\n"
            f"facts: {json.dumps(board['facts'], ensure_ascii=False)[:600]}\n"
            "ตอบเป็น envelope เท่านั้น (ครบทุกคีย์):\nDELTA: ข้อมูลใหม่ (หรือ NONE)\nCHALLENGE: ข้อบกพร่อง/ความเสี่ยง\n"
            "FACT_REFS: [F#]... หรือ NONE\nCONFIDENCE: HIGH|MED|LOW\nACTION: PROPOSE|CRITIQUE|NEED_TOOL|CONSENSUS\nNEXT: ขั้นถัดไปสั้น ๆ\n"
            "ห้ามแต่งตัวเลข — ถ้าตัวเลขไม่รู้ที่มา ใส่ (ต้องเช็ค) หลังตัวเลขนั้น")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("goal")
    ap.add_argument("--rounds", type=int, default=2)
    ap.add_argument("--budget", type=float, default=0.015)
    ap.add_argument("--no-post", action="store_true")
    a = ap.parse_args()
    goal = a.goal.strip()
    topic = hashlib.md5(goal.encode()).hexdigest()[:10]
    c = store()
    c.execute("INSERT OR IGNORE INTO boards(topic,goal,created,updated) VALUES(?,?,?,?)", (topic, goal, int(time.time()), int(time.time())))
    c.commit()
    row = c.execute("SELECT facts,rejected,draft,rounds FROM boards WHERE topic=?", (topic,)).fetchone()
    board = {"facts": json.loads(row[0]), "rejected": json.loads(row[1]), "draft": row[2]}
    def say(name, msg):
        print(f"\n[{name}] {msg}")
        if not a.no_post: post(name, msg)
        logln(f"**{name}:** {msg}\n")
        try:
            c.execute("INSERT INTO transcripts(topic,ts,name,text,parsed) VALUES(?,?,?,?,?)",
                      (topic, int(time.time()), name, msg[:2000], 1 if parse_env(msg) else 0))
            c.commit()
        except Exception:
            pass
    if not a.no_post: post("Ka · Order", f"📋 งาน v2: {goal}")
    turns = []
    t0 = time.time(); cost = 0.0
    # Round 1 — BLIND: แต่ละบอทตอบเองโดยไม่เห็นกัน
    for profile, name, role in BOTS:
        p = base_prompt(name, role, goal, board) + "\n\n[ROUND 1 — BLIND: ห้ามอ้างเพื่อน]\nจงตอบตามแบบฟอร์ม"
        txt = ask_hermes(profile, name, role, p)
        env = parse_env(txt)
        if not env:
            say(name, "⚠️ ENVELOPE INVALID (ขาดคีย์) — ขอให้ตอบใหม่ตามแบบฟอร์ม")
            txt = ask_hermes(profile, name, role, p + "\n\nคำตอบก่อนหน้าไม่ได้ตามแบบฟอร์ม — ต้องมี DELTA/CHALLENGE/FACT_REFS/CONFIDENCE/ACTION/NEXT ครบ")
            env = parse_env(txt)
        if env:
            dup = max([overlap(txt, t) for t in turns] or [0])
            if dup > 0.55:
                say(name, "⚠️ REJECT novelty: ซ้ำกับข้อความก่อนหน้า >55% (ไม่นับ)")
                continue
            if re.search(r"\d", env.get("DELTA", "")) and env.get("FACT_REFS", "NONE").upper() == "NONE" and "(ต้องเช็ค)" not in txt and "[ESTIMATE]" not in txt:
                txt = txt + "\n⚠️ [FACT_ID_LOCK] มีตัวเลขที่ไม่มี [F#] / (ต้องเช็ค)"
            board["facts"].append(f"[F{len(board['facts'])+1}] {name}: {env.get('DELTA','')[:200]}")
            turns.append(txt)
            say(name, txt)
        else:
            say(name, txt[:600] + "\n⚠️ still invalid envelope — บันทึกเป็น rejected")
            board["rejected"].append(txt[:200])
    # Red-teamer (คนละตระกูลโมเดล = gemini) อ่านทุกอย่าง + กติกา memory
    ctx = "\n\n".join(f"[{BOTS[i][1]}] {t}" for i, t in enumerate(turns)) or "(ไม่มี valid turn)"
    rt_prompt = (f"คุณคือ Red-Teamer (คนละโมเดลจากทีม) งาน: {goal}\n"
                 f"กติกา: ห้ามเห็นด้วยจนกว่าจะเจอ failure mode ≥2 อย่าง หรือ ข้ออ้างที่ยังไม่ยืนยัน\nfacts/ความเสี่ยง: {json.dumps(board['facts'], ensure_ascii=False)[:800]}\n"
                 "คำตอบของทีม:\n" + ctx[:2000] + "\n\nตอบตามแบบฟอร์ม envelope เดียวกัน (DELTA/CHALLENGE/FACT_REFS/CONFIDENCE/ACTION/NEXT)")
    rt = red_team(rt_prompt)
    dup_rt = max([overlap(rt, t) for t in turns] or [0])
    if dup_rt > 0.55:
        rt = f"[guard] Red-Teamer ซ้ำกับข้อความเดิม {dup_rt:.0%} > 55% — ตัดออก"
        env = None
    else:
        env = parse_env(rt)
    turns.append(rt)
    board["facts"].append("[F-rt] Red-Teamer: " + (env.get("CHALLENGE", "") if env else rt[:200]))
    say("Red-Teamer", rt[:900])
    # NEED_TOOL handling (best effort): [NEED_TOOL: read PATH] หรือ [NEED_TOOL: search QUERY]
    m = re.search(r"NEED_TOOL\s*:\s*(read|search)\s+(.+?)\]", ctx + "\n" + rt)
    if m:
        kind, arg = m.group(1), m.group(2).strip()
        tool_out = ""
        if kind == "read" and os.path.exists(arg):
            tool_out = open(arg, errors="replace").read()[:800]
        elif kind == "search":
            r = subprocess.run(["python3", BIN + "/file_index.py", "search", arg], capture_output=True, text=True, timeout=60)
            tool_out = (r.stdout or "")[:600]
        if tool_out:
            board["facts"].append(f"[F-T{len(board['facts'])+1}] tool:{kind} {arg[:40]} => {tool_out[:200]}")
            say("Tool", "🔧 " + tool_out[:500])
    # Consensus / decision
    action_all = " ".join(re.findall(r"ACTION\s*:\s*(\S+)", ctx + rt, re.I))
    cons = "CONSENSUS" in action_all.upper()
    cost = round(cost, 4)
    rounds = board.get("rounds", 0) + 1 if False else 1
    st = "consensus" if cons else "open"
    c.execute("UPDATE boards SET facts=?, rejected=?, rounds=?, status=?, updated=? WHERE topic=?",
              (json.dumps(board["facts"], ensure_ascii=False), json.dumps(board["rejected"], ensure_ascii=False), rounds, st, int(time.time()), topic))
    c.commit()
    summary = ("✅ **CONSENSUS**" if cons else "⚠️ **ยังไม่ได้ข้อสรุป — Decision Card**") + f"\nใช้เวลา {time.time()-t0:.0f}s · facts {len(board['facts'])} · cost ~${cost:.4f}\n"
    if cons:
        try:
            subprocess.run(["python3", BIN + "/memory.py", "add", "decision", f"team v2 consensus: {goal} => " + board["facts"][-1][:200]], capture_output=True, timeout=20)
        except Exception:
            pass
    else:
        summary += "A) ใช้ข้อเสนอของทีม (DELTA ล่าสุด)  B) ให้ Red-Teamer เป็นผู้ตัดสิน\n→ ตอบ A หรือ B เพื่อให้ผมสรุปต่อ"
    if not a.no_post: post("Ka · Summary", summary)
    print("\n" + summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
