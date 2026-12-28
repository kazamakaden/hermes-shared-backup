#!/usr/bin/env python3
"""_post_multiaccount.py — โพสต์สรุปเรื่องใช้ API อื่น / หลายบัญชี + แนบรายงาน"""
import json, pathlib, subprocess

BASE = pathlib.Path("/root/hermes_shared")
env = {}
for l in (pathlib.Path("/root/.hermes/.env")).read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
tok = env["DISCORD_BOT_TOKEN"]
CH = "1571003475179868270"

msg = """📜 **วิจัย: ใช้ API ค่ายอื่นได้ไหม + สมัครหลายบัญชีเพื่อเพิ่มโควตาฟรี ได้หรือไม่**

**คำตอบสั้น**
1) **ใช้ API ค่ายอื่นได้** — ไม่มี ToS ของ Google/Groq/OpenAI/HF ห้ามสมัครผู้ให้บริการหลายราย (คนละบริษัท) เราใช้ 6 ค่ายฟรีอยู่แล้ว = ถูกกฎ
2) **สมัครหลายบัญชี/หลายอีเมลเพื่อเพิ่มโควตา = ผิดชัดเจน** อย่างน้อยที่ Groq

**หลักฐานตรงจาก Groq Acceptable Use Policy** (quote):
"not to ... use the Cloud Services and AI Model Services: - beyond published parameters, rate limits, or use limitations, including by **registering multiple accounts** or **orchestrating usage between multiple organizations**"
→ และห้าม "intentionally circumvent ... abuse protections" ด้วย
console.groq.com/docs/legal/ai-policy

**ค่ายอื่น** (Google APIs ToS / OpenAI / Hugging Face): **ไม่พบข้อมูล**ที่เขียนห้ามหลายบัญชีโดยตรงในเอกสารที่ดึงมา — ผมไม่เดาว่าอนุญาต รายงานเขียนว่า "ไม่พบข้อมูล"
Cloudflare: ดึงเอกสารไม่สำเร็จ (429) → ไม่พบข้อมูล

**บทลงโทษ** (ระงับคีย์/แบน/ลบคีย์): **ไม่พบข้อมูล**ในเอกสารทั้ง 4 แหล่ง — ไม่ยืนยันว่าไม่มี เพียงแต่ไม่มีในเอกสารที่อ่าน

**ทางได้โควตาเพิ่มแบบถูกกฎ (3 ข้อ)**
1. หมุนเวียน 6 ค่ายที่มีอยู่ + backoff เมื่อเจอ 429 (ทำแล้วใน route.sh)
2. ลด token ต่อรอบ: ตัด MCP server ที่ไม่ใช้ (MCP 1 ตัวกินถึง 18,000 tokens/รอบ) → ได้ความจุคืนฟรี
3. ถ้าต้องเกินจริง ๆ: ขอ exception กับผู้ให้บริการ หรือจ่าย pay-as-you-go (HF ซื้อเครดิตได้)

**ไม่มีการจ้าง AI เพิ่มตามที่พี่สั่ง** — งานนี้วิจัยอย่างเดียว ไม่เพิ่ม engine ใด ๆ"""

p = pathlib.Path("/tmp/multi_msg.json")
p.write_text(json.dumps({"content": msg[:1950], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
args = ["curl", "-sS", "-X", "POST", f"https://discord.com/api/v10/channels/{CH}/messages",
        "-H", "Authorization: Bot " + tok, "-F", "payload_json=@" + str(p),
        "-F", "files[0]=@" + str(BASE / "research/multiaccount.report.md")]
out = subprocess.run(args, capture_output=True, text=True).stdout
try:
    d = json.loads(out)
    print("MSG", d.get("id"), [(a["filename"], a["size"]) for a in d.get("attachments", [])])
except Exception:
    print("resp:", out[:300])
