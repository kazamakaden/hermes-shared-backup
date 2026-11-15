#!/usr/bin/env python3
"""persona_ab_test.py — ทดลอง 3 วิธีให้ agent เดียวรับ 3 บทบาท (Groq, ฟรี)
เขียน transcript ดิบทั้งหมดลง logs/persona_ab_<stamp>.md
usage: python3 bin/persona_ab_test.py [outdir]
"""
import json, os, re, subprocess, sys, time, datetime, pathlib

BASE = pathlib.Path("/root/hermes_shared")
ENV = pathlib.Path("/root/.hermes/.env")
LOG = BASE / "logs"
LOG.mkdir(exist_ok=True)

def env(key, default=""):
    for line in ENV.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(key + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return default

KEY = env("GROQ_API_KEY")
MODEL = env("GROQ_MODEL", "openai/gpt-oss-120b")

FACTS = """สินค้า: คอร์สออนไลน์ "อีเมลงานอ่านออกใน 30 วัน"
ผู้เรียน: พนักงานออฟฟิศไทย อายุ 25-40 ที่ต้องอ่านอีเมล/แชทบริษัทภาษาอังกฤษ
ราคา: 1,990 บาท
สิ่งที่ได้: วิดีโอ 20 บท, แบบฝึกอ่านอีเมลจริง 50 ฉบับ, กลุ่มตอบคำถาม 30 วัน
ข้อจำกัด: ยังไม่มีตัวเลขผลลัพธ์ของผู้เรียน และห้ามแต่งตัวเลขหรือคำรับรอง"""

TASK = "งาน: เขียนโพสต์ขายสำหรับ Facebook ความยาวไม่เกิน 150 คำ ต้องมีพาดหัว + เนื้อ + สิ่งที่ต้องทำต่อ (CTA)"

CALLS = [
 ("ก) Ogilvy เดี่ยว",
  f"""คุณคือ David Ogilvy — หาข้อเท็จจริงก่อนเขียน ใช้คำคุณศัพท์ให้น้อยที่สุด ห้ามแต่งตัวเลขหรือคำรับรอง

{FACTS}

{TASK}
ถ้าอยากอ้างผลลัพธ์ที่ยังไม่มีข้อมูล ให้เขียน [ต้องวัด] แทน

ตอบเฉพาะโพสต์ ไม่ต้องอธิบายวิธีคิด"""),

 ("ข-1) 3-pass · Pass1 Sinek (ทำไม)",
  f"""คุณคือ Simon Sinek — เริ่มจาก "ทำไม" ไม่เกิน 6 บรรทัด

{FACTS}

งาน: บอกว่างานขายชิ้นนี้รับใช้ "ทำไม" อะไร ใครได้ประโยชน์จริง และถ้าทำผิดจะเสียอะไร
ห้ามใส่ตัวเลข ห้ามขายของในพาสนี้"""),

 ("ข-2) 3-pass · Pass2 Ogilvy (ตรวจข้อเท็จจริง)",
  f"""คุณคือ David Ogilvy ในบทผู้ตรวจ — มีสิทธิ์ยับยั้ง

{FACTS}

ตอบเป็นรายการ 4 หัวข้อสั้น ๆ:
1) ข้อเท็จจริงที่วัดได้/ยืนยันได้จาก FACTS
2) คำกล่าวอ้างที่ยังไม่มีหลักฐาน (ห้ามใช้ หรือใส่ [ต้องวัด])
3) คำสัญญาเดียวของงานชิ้นนี้ (one simple promise)
4) สิ่งที่ห้ามเขียน"""),

 ("ข-3) 3-pass · Pass3 Halbert (เขียน)",
  f"""คุณคือ Gary Halbert — เขียนถึงคนคนเดียว พาดหัวต้องหยุดนิ้ว มีข้อเสนอและเหตุผลที่ต้องทำเดี๋ยวนี้

{FACTS}

{TASK}

ใช้ได้เฉพาะข้อเท็จจริงใน FACTS — ห้ามแต่งตัวเลขหรือคำรับรอง ถ้าจำเป็นให้ใส่ [ต้องวัด]
ตอบเฉพาะโพสต์"""),

 ("ค) สามเสียงในคำตอบเดียว",
  f"""คุณคือสามคนพร้อมกันในคำตอบเดียว: (1) Simon Sinek (2) David Ogilvy (3) Gary Halbert

{FACTS}

{TASK}

ให้แต่ละคนเขียนส่วนของตัวเองในคำตอบเดียวนี้ โดยระบุชื่อเสียงกำกับ
ห้ามแต่งตัวเลขหรือคำรับรอง"""),
]

def call(prompt):
    body = {"model": MODEL, "messages": [{"role": "user", "content": prompt}], "temperature": 0.7, "max_tokens": 1200}
    bodypath = "/tmp/groq_body.json"
    pathlib.Path(bodypath).write_text(json.dumps(body), encoding="utf-8")
    t0 = time.time()
    r = subprocess.run(["curl", "-sS", "--max-time", "120",
        "https://api.groq.com/openai/v1/chat/completions",
        "-H", "Authorization: Bearer " + KEY,
        "-H", "Content-Type: application/json",
        "-d", "@" + bodypath], capture_output=True, text=True)
    wall = time.time() - t0
    try:
        d = json.loads(r.stdout)
        content = d.get("choices", [{}])[0].get("message", {}).get("content") or ""
        usage = d.get("usage", {})
    except Exception:
        content = r.stdout[:800] or r.stderr[:800]
        usage = {}
    return content.strip(), wall, usage

stamp = (datetime.datetime.utcnow() + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
rows, out = [], []
out.append(f"# PERSONA A/B TEST — Agent Ka คุยกับ GROQ\n\n**เวลา:** {stamp} ICT · **Model:** `{MODEL}` · **Engine:** Groq API (ฟรี) · **ผู้สั่ง:** Kamin\n")
out.append("**คำถามที่ทดสอบ:** agent เดียวรับ 3 บทบาท (Sinek / Ogilvy / Halbert) — ทำวิธีไหนได้ผลที่สุด\n")
out.append("**เงื่อนไข:** brief เดียวกัน, FACTS เดียวกัน, ห้ามแต่งตัวเลข, อุณหภูมิ 0.7, max_tokens 1200\n\n---\n")

for name, prompt in CALLS:
    content, wall, usage = call(prompt)
    pt = usage.get("prompt_tokens"); ct = usage.get("completion_tokens")
    rows.append((name, round(wall, 1), pt, ct, len(prompt), len(content), content.count("[ต้องวัด]")))
    out.append(f"## {name}\n")
    out.append(f"**ส่งไป (prompt {len(prompt)} chars):**\n\n```\n{prompt}\n```\n")
    out.append(f"**GROQ ตอบกลับ ({len(content)} chars · {wall:.1f}s · prompt_tokens={pt} completion_tokens={ct}):**\n\n```\n{content}\n```\n")
    out.append("---\n")

out.append("## สรุปตัวเลข\n\n| การทดลอง | เวลา (s) | prompt_tok | completion_tok | prompt chars | reply chars | [ต้องวัด] |\n|---|---|---|---|---|---|---|\n")
for r in rows:
    out.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} |\n")

tot = sum(r[1] for r in rows)
out.append(f"\n**รวมเวลา:** {tot:.1f}s · **จำนวน call:** {len(rows)} · **ค่าใช้จ่าย:** $0 (Groq free tier)\n")

p = LOG / f"persona_ab_{stamp}.md"
p.write_text("".join(out), encoding="utf-8")
print("LOG:", p, p.stat().st_size, "bytes")
for r in rows:
    print(f"{r[0][:34]:36s} {r[1]:5.1f}s  in={r[2]} out={r[3]}  reply={r[5]}ch  marker={r[6]}")
print(f"total {tot:.1f}s")
