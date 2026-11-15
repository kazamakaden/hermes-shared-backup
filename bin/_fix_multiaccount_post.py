#!/usr/bin/env python3
"""_fix_multiaccount_post.py — ลบโพสต์ที่ไม่มีข้อความ แล้วโพสต์ใหม่ (content เป็น string ตรง ๆ)"""
import json, pathlib, subprocess

BASE = pathlib.Path("/root/hermes_shared")
env = {}
for l in (pathlib.Path("/root/.hermes/.env")).read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
tok = env["DISCORD_BOT_TOKEN"]
CH = "1571003475179868270"
OLD = "1571319120425918484"

subprocess.run(["curl", "-sS", "-X", "DELETE", f"https://discord.com/api/v10/channels/{CH}/messages/{OLD}",
                "-H", "Authorization: Bot " + tok], capture_output=True, text=True)

msg = """📜 **วิจัย: ใช้ API ค่ายอื่นได้ไหม + สมัครหลายบัญชีเพื่อเพิ่มโควตาฟรี ได้หรือไม่**

**คำตอบสั้น**
1) **ใช้ API ค่ายอื่นได้** — ไม่มี ToS ของ Google/Groq/OpenAI/HF ห้ามสมัครผู้ให้บริการหลายราย (คนละบริษัท) เราใช้ 6 ค่ายฟรีอยู่แล้ว = ถูกกฎ
2) **สมัครหลายบัญชี/หลายอีเมลเพื่อเพิ่มโควตา = ผิดชัดเจน** อย่างน้อยที่ Groq

**หลักฐานตรงจาก Groq Acceptable Use Policy**
"not to ... use the Cloud Services and AI Model Services: - beyond published parameters, rate limits, or use limitations, including by registering multiple accounts or orchestrating usage between multiple organizations"
และห้าม "intentionally circumvent ... abuse protections"
console.groq.com/docs/legal/ai-policy

**ค่ายอื่น** (Google APIs ToS / OpenAI / Hugging Face): ไม่พบข้อมูลที่เขียนห้ามหลายบัญชีโดยตรงในเอกสารที่ดึงมา — ผมไม่เดาว่าอนุญาต รายงานเขียนว่า "ไม่พบข้อมูล"
Cloudflare: ดึงเอกสารไม่สำเร็จ (429) → ไม่พบข้อมูล

**บทลงโทษ** (ระงับคีย์/แบน/ลบคีย์): ไม่พบข้อมูลในเอกสารทั้ง 4 แหล่ง — ไม่ได้หมายความว่าไม่มี เพียงแต่ไม่มีในเอกสารที่อ่าน

**ทางได้โควตาเพิ่มแบบถูกกฎ (3 ข้อ)**
1. หมุนเวียน 6 ค่ายที่มีอยู่ + backoff เมื่อเจอ 429 (ทำแล้วใน route.sh)
2. ลด token ต่อรอบ: ตัด MCP server ที่ไม่ใช้ (1 ตัวกินถึง 18,000 tokens/รอบ) = ได้ความจุคืนฟรี
3. ถ้าต้องเกินจริง: ขอ exception กับผู้ให้บริการ หรือจ่าย pay-as-you-go

**ไม่มีการจ้าง AI เพิ่มตามที่พี่สั่ง** — วิจัยอย่างเดียว ไม่เพิ่ม engine"""

args = ["curl", "-sS", "-X", "POST", f"https://discord.com/api/v10/channels/{CH}/messages",
        "-H", "Authorization: Bot " + tok,
        "-F", f"content={msg[:1950]}",
        "-F", "allowed_mentions={\"parse\":[]}",
        "-F", "files[0]=@" + str(BASE / "research/multiaccount.report.md")]
out = subprocess.run(args, capture_output=True, text=True).stdout
try:
    d = json.loads(out)
    print("MSG", d.get("id"), "LEN", len(d.get("content", "")), [(a["filename"], a["size"]) for a in d.get("attachments", [])])
except Exception:
    print("resp:", out[:300])
