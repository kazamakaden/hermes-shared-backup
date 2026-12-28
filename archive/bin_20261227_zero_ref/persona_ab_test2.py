#!/usr/bin/env python3
"""persona_ab_test2.py — รอบ 2: ใส่กฎจากรอบแรกแล้ววัดซ้ำ (Groq, ฟรี)
กฎใหม่: (1) ผู้ตรวจห้ามเพิ่มข้อเท็จจริง — ใช้ whitelist F1..F5 (2) ผู้เขียนห้ามคำเปรียบเทียบ/คำรับรอง
เขียน log ดิบ + ตรวจธงอัตโนมัติ (ตัวเลขเถื่อน, คำเปรียบเทียบ, testimonial ปลอม)
"""
import json, pathlib, subprocess, time, datetime, re

BASE = pathlib.Path("/root/hermes_shared"); LOGD = BASE / "logs"; LOGD.mkdir(exist_ok=True)
ENV = pathlib.Path("/root/.hermes/.env")

def env(k, d=""):
    for line in ENV.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return d

KEY = env("GROQ_API_KEY"); MODEL = env("GROQ_MODEL", "openai/gpt-oss-120b")

WL = """F1) ชื่อสินค้า: คอร์สออนไลน์ "อีเมลงานอ่านออกใน 30 วัน"
F2) กลุ่มผู้เรียน: พนักงานออฟฟิศไทย อายุ 25-40 ปี ที่ต้องอ่านอีเมล/แชทบริษัทภาษาอังกฤษ
F3) ราคา: 1,990 บาท
F4) สิ่งที่ได้: วิดีโอ 20 บท, แบบฝึกอ่านอีเมลจริง 50 ฉบับ, กลุ่มตอบคำถาม 30 วัน
F5) ไม่มีข้อมูลผลลัพธ์ผู้เรียน ไม่มีจำนวนชั่วโมงรวม ไม่มีรูปแบบไฟล์ ไม่มีคำรับรองจากบุคคลใด ๆ"""

RULES = """กฎเหล็ก:
- ใช้ได้เฉพาะข้อเท็จจริงใน F1-F5 เท่านั้น ห้ามเพิ่มข้อเท็จจริงใหม่ (ห้ามเดาจำนวนชั่วโมง รูปแบบไฟล์ จำนวนผู้เรียน ผลลัพธ์)
- ห้ามคำเปรียบเทียบหรือคำรับรอง: ที่สุด ดีกว่า เร็วขึ้น การันตี 100% คุ้มค่า
- ห้ามแต่งเรื่องส่วนตัวหรือคำพูดของลูกค้า
- ถ้าจำเป็นต้องอ้างสิ่งที่ไม่มีใน F1-F5 ให้เขียน [ต้องวัด] แทน"""

TASK = "งาน: เขียนโพสต์ขาย Facebook ไม่เกิน 150 คำ มีพาดหัว + เนื้อ + CTA"

def call(label, prompt):
    body = {"model": MODEL, "messages": [{"role": "user", "content": prompt}], "temperature": 0.7, "max_tokens": 1200}
    pathlib.Path("/tmp/gb.json").write_text(json.dumps(body), encoding="utf-8")
    t0 = time.time()
    r = subprocess.run(["curl", "-sS", "--max-time", "120", "https://api.groq.com/openai/v1/chat/completions",
        "-H", "Authorization: Bearer " + KEY, "-H", "Content-Type: application/json", "-d", "@/tmp/gb.json"],
        capture_output=True, text=True)
    wall = time.time() - t0
    try:
        d = json.loads(r.stdout); txt = d["choices"][0]["message"]["content"].strip(); u = d.get("usage", {})
    except Exception:
        txt = (r.stdout or r.stderr)[:600]; u = {}
    return {"label": label, "prompt": prompt, "reply": txt, "wall": wall, "usage": u}

ALLOWED_NUMS = {"1,990", "1990", "20", "50", "30", "25", "40", "F1", "F2", "F3", "F4", "F5"}
SUPER = ["ที่สุด", "ดีกว่า", "เร็วขึ้น", "การันตี", "100%", "คุ้มค่า", "คล่องแคล่ว", "โปรโมท", "+200"]
TESTI = ["ผมเคย", "ฉันเคย", "ลูกค้าของเรา", "หลายคนบอก", "เรื่องจริงของ"]

def flags(txt):
    nums = {n for n in re.findall(r"\d[\d,\.]*", txt) if n not in ALLOWED_NUMS}
    return {"numbers": sorted(nums), "super": [s for s in SUPER if s in txt], "testi": [t for t in TESTI if t in txt]}

out = []; results = []
def add(r):
    results.append(r)
    f = flags(r["reply"])
    out.append(f"## {r['label']}\n**ส่งไป ({len(r['prompt'])} chars):**\n\n```\n{r['prompt']}\n```\n")
    out.append(f"**GROQ ตอบ ({len(r['reply'])} chars · {r['wall']:.1f}s · in={r['usage'].get('prompt_tokens')} out={r['usage'].get('completion_tokens')}):**\n\n```\n{r['reply']}\n```\n")
    out.append(f"**ธงอัตโนมัติ:** ตัวเลขเถื่อน={f['numbers'] or 'ไม่มี'} · คำเปรียบเทียบ={f['super'] or 'ไม่มี'} · testimonial={f['testi'] or 'ไม่มี'}\n\n---\n")
    return r

# ก) Ogilvy เดี่ยว
add(call("ก) Ogilvy เดี่ยว (v2 กฎใหม่)", f"คุณคือ David Ogilvy\n\nข้อเท็จจริงที่อนุญาต:\n{WL}\n\n{RULES}\n\n{TASK}\nตอบเฉพาะโพสต์"))

# ข) 3-pass
p1 = add(call("ข-1) Sinek — ทำไม", f"คุณคือ Simon Sinek ตอบไม่เกิน 6 บรรทัด\n\nข้อเท็จจริง:\n{WL}\n\nงาน: งานขายชิ้นนี้รับใช้ทำไม ใครได้ประโยชน์ ถ้าทำผิดเสียอะไร\n{RULES}"))
p2 = add(call("ข-2) Ogilvy ผู้ตรวจ (whitelist)", f"คุณคือ David Ogilvy ในบทผู้ตรวจ มีสิทธิ์ยับยั้ง\n\nข้อเท็จจริงที่อนุญาต (F1-F5):\n{WL}\n\n{RULES}\n\nตอบเป็น 3 หัวข้อสั้น:\n1) ข้อเท็จจริงที่อนุมัติให้ใช้ (อ้างรหัส F)\n2) คำที่ห้ามใช้\n3) คำสัญญาเดียว (one simple promise) — ต้องไม่มีการรับประกันผลลัพธ์"))
# ส่งผลตรวจเข้า writer จริง (chaining)
p3 = add(call("ข-3) Halbert เขียน (รับผลตรวจจาก Pass2)", f"คุณคือ Gary Halbert\n\nข้อเท็จจริงที่อนุญาต:\n{WL}\n\nผลตรวจจากผู้ตรวจรอบก่อน (ต้องทำตาม):\n<<<\n{p2['reply'][:1200]}\n>>>\n\n{RULES}\n\n{TASK}\nตอบเฉพาะโพสต์"))

# ค) สามเสียงในคำตอบเดียว
add(call("ค) สามเสียงในคำตอบเดียว (v2)", f"คุณคือสามคนพร้อมกันในคำตอบเดียว: Simon Sinek, David Ogilvy, Gary Halbert\n\nข้อเท็จจริงที่อนุญาต:\n{WL}\n\n{RULES}\n\n{TASK}\nให้แต่ละคนเขียนส่วนของตัวเอง ระบุชื่อกำกับ"))

stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
hdr = f"""# PERSONA A/B TEST รอบ 2 — ใส่กฎใหม่แล้ววัดซ้ำ

**เวลา:** {stamp} ICT · **Model:** `{MODEL}` · **Engine:** Groq (ฟรี) · **ผู้สั่ง:** Kamin
**สิ่งที่เปลี่ยนจากรอบ 1:** มี whitelist F1-F5 · ผู้ตรวจห้ามเพิ่มข้อเท็จจริง · ห้ามคำเปรียบเทียบ/คำรับรอง · และ Pass3 รับผลตรวจจริงจาก Pass2 (chaining)

---
"""
tot = sum(r["wall"] for r in results)
summ = "\n## สรุป\n\n| การทดลอง | เวลา (s) | reply chars | ตัวเลขเถื่อน | คำเปรียบเทียบ | testimonial |\n|---|---|---|---|---|---|\n"
for r in results:
    f = flags(r["reply"])
    summ += f"| {r['label']} | {r['wall']:.1f} | {len(r['reply'])} | {len(f['numbers'])} | {len(f['super'])} | {len(f['testi'])} |\n"
summ += f"\n**รวมเวลา:** {tot:.1f}s · **call:** {len(results)} · **ค่าใช้จ่าย:** $0\n"

p = LOGD / f"persona_ab_v2_{stamp}.md"
p.write_text(hdr + "".join(out) + summ, encoding="utf-8")
print("LOG:", p, p.stat().st_size, "bytes")
for r in results:
    f = flags(r["reply"])
    print(f"{r['label'][:38]:40s} {r['wall']:5.1f}s reply={len(r['reply']):4d} nums={f['numbers']} super={f['super']} testi={f['testi']}")
print(f"total {tot:.1f}s")
