#!/usr/bin/env python3
"""_post_yolo.py — โพสต์สรุป YOLO risk + แนบรายงานวิจัยและไฟล์วิเคราะห์"""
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

msg = """🔓 **YOLO ให้ Agent Ka — ตอบจากความเสี่ยงจริงของเครื่องเรา**

**สรุป: เปิดได้ แต่ไม่ใช่แบบเปิดโล่งตอนนี้**

**Docker กันได้บางเรื่อง และไม่ได้กันเรื่องที่อันตรายที่สุด**
• ✅ กัน: โค้ดทดสอบที่รันใน /tmp พัง/ลูป/ทำไฟล์เต็ม
• ❌ ไม่กัน: `ssh root@172.17.0.1` (ไม่ต้องรหัส) → สั่งอะไรบน host ก็ได้
• ❌ ไม่กัน: `/shared` เป็น bind mount → `rm -rf /shared/*` ลบของจริงบน host ทันที
• ❌ ไม่กัน: .env 39 คีย์ (DeepSeek/Gemini/Groq/Brave/Supabase/Discord) → `curl` ส่งออกนอกได้ในคำสั่งเดียว

**แก้ยังไงให้เปิดได้ (4 ข้อ)**
1. Deny-list ก่อน: บล็อก 3 กลุ่ม = ทำลายไฟล์ (rm -rf, find -delete, dd), ทำลาย git (push --force, reset --hard), คีย์รั่ว (เขียน .env, curl | sh) + `ssh`, `crontab`
2. ให้ session YOLO เห็นคีย์น้อยที่สุด (ไม่เอา Discord/Supabase token เข้า session ทดสอบ)
3. ตัด ssh-to-host ออกจาก session ที่ YOLO — งาน host ค่อยเปิด session ปกติ
4. Log ทุกคำสั่ง เก็บ 7 วัน

**ห้ามเด็ดขาด 3 ข้อ**
1. YOLO ใน session ที่มี ssh root@host + คีย์ครบ
2. YOLO กับงานเขียนทับ config.yaml / cron / .env
3. YOLO กับเนื้อหาจากเว็บที่ยังไม่ตรวจ (prompt injection)

**คำตอบใช้งานจริง**
• ทดสอบโค้ดใน docker → YOLO คุ้ม เสี่ยงต่ำ
• งานดูแลระบบ/ไฟล์จริง/cron/คีย์ → ไม่ควร YOLO

อ้างอิง: rulesell.com/topic/yolo-mode · OWASP AI secure coding · Claude agent containment"""

p = pathlib.Path("/tmp/yolo.json")
p.write_text(json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
r1 = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                     "-H", "Content-Type: application/json", "-d", "@" + str(p)], capture_output=True, text=True).stdout
try:
    d1 = json.loads(r1); print("MSG1", d1.get("id"), "LEN", len(d1.get("content", "")))
except Exception:
    print("raw:", r1[:200]); raise SystemExit(1)

for i, f in enumerate(["research/yolo.report.md", "YOLO_RISK_OUR_SETUP.md"]):
    r = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                        "-F", f"content=ไฟล์ที่ {i+1}: {f}",
                        "-F", f"files[0]=@" + str(BASE / f)], capture_output=True, text=True).stdout
    try:
        d = json.loads(r); print("MSG", d.get("id"), [(a["filename"], a["size"]) for a in d.get("attachments", [])])
    except Exception:
        print("raw:", r[:160])
