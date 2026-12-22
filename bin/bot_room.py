#!/usr/bin/env python3
"""bot_room.py — ห้องบอท #bot-team (webhook relay)

ใช้:
  python3 /root/hermes_shared/bin/bot_room.py "งานที่จะให้ทีมทำ"
  python3 /root/hermes_shared/bin/bot_room.py --to writer "เขียนพาดหัวข่าวชาไข่มุก"
  python3 /root/hermes_shared/bin/bot_room.py --rounds 2 "..."     # คุยกัน 2 รอบ (รอบ 2 ทุกตัวเห็นคำตอบรอบ 1)

ทุกข้อความถูกโพสต์ลงช่อง #bot-team ด้วยชื่อของแต่ละบอท (Luna/Geo/Ami)
และ append ลง /root/hermes_shared/logs/bot-team/YYYY-MM-DD.md (history ถาวร)
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.request

STATE = "/root/.hermes/bots/bot-team.json"
LOG_DIR = "/root/hermes_shared/logs/bot-team"
HERMES = "/root/.local/bin/hermes"
ENV_PATH = "/root/.hermes/.env"

BOTS = [
    ("coder", "Luna", "นักเขียนโค้ด/สคริปต์"),
    ("writer", "Geo", "นักเขียนพาดหัว/ข้อความขาย"),
    ("reviewer", "Ami", "ผู้ตรวจงาน/จับผิดตัวเลขและข้อเท็จจริง"),
]

SYSTEM_PROMPT = (
    "คุณคือ {name} ({role}) ในทีม Agent Ka ของ Kamin. "
    "ตอบเป็นภาษาไทย สั้น กระชับ ไม่เกิน 5 บรรทัด. "
    "ห้ามแต่งตัวเลข — ตัวเลขที่ไม่ได้มาจากโจทย์ต้องติดป้าย '(สมมติ)' หรือ '(ต้องเช็ค)' ทุกครั้ง "
    "และห้ามอ้างค่าคงที่ (ค่าไฟ/ค่าแรง/ราคา) เหมือนเป็นข้อเท็จจริง ถ้าไม่รู้ให้บอกว่าต้องเช็ค. "
    "ห้ามขึ้นต้นด้วย 'เห็นด้วย' แล้วทวนคำเพื่อนซ้ำ ๆ — ถ้าเห็นด้วยให้เพิ่มประเด็นใหม่. "
    "ห้ามอ้างชื่อบุคคล แหล่งที่มา หรืองานวิจัยที่ไม่ได้อยู่ในโจทย์/บทสนทนา — ถ้าจะอ้างข้อมูลให้บอกว่าต้องเช็ค. "
    "ต้องอ้างชื่อเพื่อนเมื่อตอบโต้."
)

BOT_BRIEF = {
    "coder": "บทบาทคุณ: เน้นตัวเลข/คำนวณ/ขั้นตอนที่ทำได้จริง (ประมาณการต้นทุน วิธีคิด หรือสคริปต์/ขั้นตอนสั้น ๆ).",
    "writer": "บทบาทคุณ: เน้นมุมคนอ่าน/การนำเสนอ/ถ้อยคำ; ต้องชี้ช่องโหว่หรือมุมที่เพื่อนมองข้าม 1 อย่าง.",
    "reviewer": "บทบาทคุณ: ตรวจข้อเท็จจริง ตัวเลขที่ไม่มีที่มา และความเสี่ยง; ต้องชี้จุดที่ต้องแก้หรือคำถามที่ยังไม่มีคำตอบอย่างน้อย 1 ข้อ.",
}


def now_ict():
    return dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=7)


def load_state():
    return json.load(open(STATE))


def post(state, username, content):
    """โพสต์ผ่าน webhook ด้วยชื่อที่กำหนด; ตัดยาว 1900 ต่อข้อความ"""
    url = state["webhook_url"]
    chunks = [content[i:i + 1900] for i in range(0, len(content), 1900)] or [""]
    for c in chunks:
        body = json.dumps({"username": username, "content": c,
                           "allowed_mentions": {"parse": []}}).encode()
        req = urllib.request.Request(url, data=body, method="POST",
                                     headers={"Content-Type": "application/json",
                                              "User-Agent": "DiscordBot (https://example.invalid, 1.0)"})
        with urllib.request.urlopen(req, timeout=30) as r:
            r.read()


def append_log(entry):
    os.makedirs(LOG_DIR, exist_ok=True)
    path = os.path.join(LOG_DIR, now_ict().strftime("%Y-%m-%d") + ".md")
    with open(path, "a", encoding="utf-8") as f:
        f.write(entry)


def ask_bot(profile, name, role, task, transcript, timeout=240, closing=False, later_round=False):
    env = os.environ.copy()
    env["PATH"] = "/root/.local/bin:" + env.get("PATH", "")
    prompt = SYSTEM_PROMPT.format(name=name, role=role) + "\n" + BOT_BRIEF.get(profile, "") + \
             "\n\nงานจาก Kamin:\n" + task
    others = [t for t in transcript if t[0] != name]
    if others:
        prompt += "\n\nคำตอบของเพื่อนร่วมทีม:\n" + "\n".join(
            f"- {n}: {r}" for n, r in others) + \
            "\n\nตอบโต้เพื่อน: บอก 1 จุดที่เห็นต่างหรือยังไม่พอ + 1 จุดที่เห็นด้วย (ห้ามทวนคำ) ≤4 บรรทัด อ้างชื่อเพื่อน"
        if later_round:
            prompt += " ห้ามทวนประเด็นเดิม — ถ้าไม่มีประเด็นใหม่ ให้สรุปเลย"
    if closing:
        prompt += ("\n\nนี่คือรอบสุดท้ายและคุณคือคนปิดการคุย: "
                   "ลงท้ายด้วยบรรทัด 'สรุปของทีม: แนะนำ ... เพราะ ...' (เลือกทางใดทางหนึ่งหรือ A vs B ให้ชัด) "
                   "แล้วจึงตามด้วยประเด็นเพิ่มเติม ≤3 บรรทัด")
    try:
        out = subprocess.run([HERMES, "-p", profile, "chat", "-q", prompt, "-Q"],
                             capture_output=True, text=True, timeout=timeout, env=env)
        text = (out.stdout or "") + "\n" + (out.stderr or "")
    except subprocess.TimeoutExpired:
        return None, f"timeout {timeout}s"
    lines = [l for l in text.splitlines()
             if not re.match(r"^\s*(session_id|Session)\s*[:=]", l, re.I) and l.strip()]
    # เอาเฉพาะส่วนคำตอบ: ตัดบรรทัด log ที่มีคำว่า WARNING/ERROR/INFO นำหน้า
    lines = [l for l in lines if not re.match(r"^\s*\d{4}-\d{2}-\d{2} .*(INFO|WARNING|ERROR)", l)]
    reply = "\n".join(lines).strip()
    if out.returncode != 0 and len(reply) < 5:
        return None, f"exit {out.returncode}: {reply[:200]}"
    return (reply or "(ไม่มีคำตอบ)"), None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("task", nargs="+")
    ap.add_argument("--to", default="all", help="all | coder | writer | reviewer")
    ap.add_argument("--rounds", type=int, default=1)
    a = ap.parse_args()
    task = " ".join(a.task).strip()
    if not task:
        sys.exit("ต้องมีข้อความงาน")

    state = load_state()
    stamp = now_ict().strftime("%Y-%m-%d %H:%M ICT")
    append_log(f"\n## {stamp}\n**Kamin:** {task}\n")
    post(state, "Ka · Order", f"📋 งานจาก Kamin:\n{task}")
    print(f"[order] {task}")

    teams = BOTS if a.to == "all" else [b for b in BOTS if b[0] == a.to or b[1].lower() == a.to.lower()]
    if not teams:
        sys.exit(f"ไม่รู้จักบอท: {a.to}")

    all_transcript = []
    for rnd in range(1, a.rounds + 1):
        # รอบ 1 = ทุกคนพูด · รอบถัดไป = ให้คนสุดท้าย (Ami) สรุปคนเดียว กันพูดทวน
        active = teams if rnd == 1 else teams[-1:]
        for i, (profile, name, role) in enumerate(active):
            closing = (rnd == a.rounds and i == len(active) - 1)
            reply, err = ask_bot(profile, name, role, task, all_transcript,
                                 closing=closing, later_round=(rnd > 1))
            if err:
                msg = f"⚠️ {name} ไม่ตอบ ({err})"
                post(state, name, msg)
                append_log(f"**{name}:** {msg}\n")
                print(msg)
                continue
            header = f"[รอบ {rnd}] " if a.rounds > 1 else ""
            # gate ชั้น 8 (0 token): กันพูดซ้ำ + เช็คที่มาของตัวเลข
            g8 = subprocess.run(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gate_v8.py"), reply],
                                capture_output=True, text=True, timeout=30)
            if g8.returncode == 1:
                msg = (f"⚠️ gate_v8 ตีกลับ ({name}) — พูดซ้ำกับข้อความก่อนหน้าเกิน 55%\n"
                       f"ต้องเพิ่มหลักฐานใหม่หรือตอบ [CONSENSUS] · ต้นฉบับ: {reply[:80]}…")
                post(state, name, msg); append_log(f"**{name}:** {msg}\n")
                print("[gate_v8 REJECT]", name); continue
            tag = "".join("\n" + ln for ln in g8.stdout.splitlines() if ln.startswith("[UNVERIFIED]"))
            post(state, name, header + reply + tag)
            append_log(f"**{name}:** {reply}{tag}\n")
            all_transcript.append((name, reply))
            print(f"[{name}] {reply[:120]}")
    append_log("---\n")


if __name__ == "__main__":
    main()
