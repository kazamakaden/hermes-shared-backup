#!/usr/bin/env python3
"""_post_status.py — โพสต์สถานะทีม + ระบบ วันนี้"""
import json, pathlib, subprocess

BASE = pathlib.Path("/root/hermes_shared")
env = {}
for l in (pathlib.Path("/root/.hermes/.env")).read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
tok = env["DISCORD_BOT_TOKEN"]
API = "https://discord.com/api/v10/channels/1571003475179868270/messages"

msg = """📊 **สถานะทีม + ระบบ (15 พ.ย. 08:40 ICT)**

**ตัวเลข:** agents 19 · skills **81** · MCP เปิด **0** (ปิดครบ 3) · กฎด่าน **23+2** · ทดสอบด่าน 28/28 · รายงานวิจัย 63 · สคริปต์ bin 110 · kb 28KB

**ทำงานอยู่**
1. YOLO + guard v1.2 — mode off · hook บล็อก ทำลายไฟล์ / ssh ทำลาย host / คีย์-config
2. Watchdog ทุก 6 ชม. — เงียบเมื่อปกติ · ตรวจ mode/enabled/capability/กฎ/พฤติกรรม
3. Tool แทน MCP — docs_local / repo_local / db_local
4. Gate งาน — check_header / check_output / order_score (A–D)
5. Routing — json/code/rules→groq · research→gemini · deep→dsh-pro · bulk→dsh

**แก้อีกจุดในเทิร์นนี้**
`ssh-any-write` จับ `2>/dev/null` เป็น false positive → แก้ให้ยกเว้น /dev/null แล้ว (ทดสอบ 3/3: date 2>/dev/null ผ่าน · echo > ข้อมูล บล็อก · cp ทับ บล็อก)

**บันทึกเป็น skill แล้ว:** `yolo-mode-guard` — ขั้นตอนสร้างด่าน +  pitfalls 6 ข้อ (allow-list ordering · `[^|;]*` · upsert · verb ที่ลืม · approval bypass · ขีดจำกัดจริง)

**ค้าง (ไม่มีอะไรพัง):** รีสตาร์ท gateway ถ้าอยากให้ v1.2 เต็มรูปแบบ · วิจัย SambaNova/Novita/OpenCode Zen (รอสถานะบัตร)"""

p = pathlib.Path("/tmp/status.json")
p.write_text(json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
r = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                    "-H", "Content-Type: application/json", "-d", "@" + str(p)], capture_output=True, text=True).stdout
try:
    print("MSG", json.loads(r).get("id"))
except Exception:
    print("raw:", r[:200]); raise SystemExit(1)

r2 = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                     "-F", "content=STATUS_20261115.md — สถานะทีม+ระบบ + บทเรียน 24 ชม.",
                     "-F", "files[0]=@" + str(BASE / "STATUS_20261115.md")], capture_output=True, text=True).stdout
try:
    d = json.loads(r2); print("MSG2", d.get("id"), [(a["filename"], a["size"]) for a in d.get("attachments", [])])
except Exception:
    print("raw2:", r2[:200])
