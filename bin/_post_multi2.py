#!/usr/bin/env python3
"""_post_multi2.py — โพสต์ 2 ข้อความ: (1) สรุปด้วย JSON (2) ไฟล์รายงานแยก"""
import json, pathlib, subprocess

BASE = pathlib.Path("/root/hermes_shared")
env = {}
for l in (pathlib.Path("/root/.hermes/.env")).read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
tok = env["DISCORD_BOT_TOKEN"]
CH = "1571003475179868270"
API = f"https://discord.com/api/v10/channels/{CH}/messages"

msg = """📜 **วิจัย: ใช้ API ค่ายอื่นได้ไหม + สมัครหลายบัญชีเพื่อเพิ่มโควตาฟรี ได้หรือไม่**

**คำตอบสั้น**
1) **ใช้ API ค่ายอื่นได้** — ไม่มี ToS ของ Google/Groq/OpenAI/HF ห้ามไปสมัครผู้ให้บริการหลายราย (คนละบริษัท) เราใช้ 6 ค่ายฟรีอยู่แล้ว = ถูกกฎ
2) **สมัครหลายบัญชี/หลายอีเมลเพื่อเพิ่มโควตา = ผิดชัดเจน** อย่างน้อยที่ Groq

**หลักฐานตรงจาก Groq Acceptable Use Policy**
"beyond published parameters, rate limits, or use limitations, including by registering multiple accounts or orchestrating usage between multiple organizations"
และห้าม "intentionally circumvent ... abuse protections"
console.groq.com/docs/legal/ai-policy

**ค่ายอื่น** (Google APIs ToS / OpenAI / Hugging Face): ไม่พบข้อความห้ามหลายบัญชีโดยตรงในเอกสารที่ดึงมา — ผมไม่เดาว่าอนุญาต รายงานเขียนว่า "ไม่พบข้อมูล"
Cloudflare: ดึงเอกสารไม่สำเร็จ (HTTP 429) → ไม่พบข้อมูล

**บทลงโทษ** (ระงับคีย์/แบน/ลบคีย์): ไม่พบข้อมูลในเอกสารทั้ง 4 แหล่ง — ไม่ได้แปลว่าไม่มี แต่ไม่มีในเอกสารที่อ่าน

**ทางได้โควตาเพิ่มแบบถูกกฎ 3 ข้อ**
1. หมุนเวียน 6 ค่ายที่มีอยู่ + backoff เมื่อเจอ 429 (ทำแล้วใน route.sh)
2. ลด token ต่อรอบ: ตัด MCP server ที่ไม่ใช้ (1 ตัวกินถึง 18,000 tokens/รอบ) = คืนความจุฟรี
3. ถ้าต้องเกินจริง: ขอ exception กับผู้ให้บริการ หรือจ่าย pay-as-you-go

**ไม่จ้าง AI เพิ่มตามที่พี่สั่ง** — วิจัยอย่างเดียว ไม่เพิ่ม engine"""

p = pathlib.Path("/tmp/m2.json")
p.write_text(json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
r1 = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                     "-H", "Content-Type: application/json", "-d", "@" + str(p)],
                    capture_output=True, text=True).stdout
try:
    d1 = json.loads(r1)
    print("MSG1", d1.get("id"), "LEN", len(d1.get("content", "")))
except Exception:
    print("MSG1 raw:", r1[:200])
    raise SystemExit(1)

rep = BASE / "research/multiaccount.report.md"
r2 = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                     "-F", "content=รายงานวิจัยฉบับเต็ม (4 แหล่งอ้างอิง · engine=gemini)",
                     "-F", "files[0]=@" + str(rep)],
                    capture_output=True, text=True).stdout
try:
    d2 = json.loads(r2)
    print("MSG2", d2.get("id"), [(a["filename"], a["size"]) for a in d2.get("attachments", [])])
except Exception:
    print("MSG2 raw:", r2[:200])
