#!/usr/bin/env python3
"""_post_score_msg.py — โพสต์สรุป 2 งานเข้า #team-info"""
import json, pathlib, subprocess

env = {}
for l in pathlib.Path("/root/.hermes/.env").read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")

tok = env["DISCORD_BOT_TOKEN"]
CH = "1571003475179868270"

msg = """📊 **ผล 2 งาน (ตามที่พี่สั่ง)**

**1) Level 11-40 รันใหม่ด้วย chain ใหม่** (90 runs · wall 362s)
• WORKER/dsh **98.6%** (28/30)
• ADVISOR/dsh-pro **97.1%** (26/30)
• GROQ **89.3%** (22/30)
เทียบรอบก่อนเกือบเท่าเดิม — chain ใหม่ไม่ได้ทำให้ groq ดีขึ้นชัด แต่ไม่ถอย

**2) ระบบให้คะแนน ORDER ก่อนทำงาน** (bin/order_score.py) ตามที่พี่บอก "ต้องคิดก่อนทำงาน"
• ฟิลด์ครบ 30 · header ≤50 15 · DONE วัดได้ 15 · FORMAT มีลิมิต 15 · FACTS มีเลข 10 · CAP ห้ามอะไร 10 · ยาว ≤1 หน้า 5
• เกรด A ≥85 ส่งได้ · B 70-84 ส่งได้แต่แก้ · C 50-69 แก้ก่อน · D <50 ห้ามส่ง (exit 6)

ทดสอบแล้ว:
• ORDER ดี → **90/100 A**
• คำสั่งเล่า ๆ "ช่วยเขียนโค้ดให้หน่อย" → **20/100 D ห้ามส่ง**
• ORDER จริงเมื่อคืน (growth-review) → **91/100 A**
• ORDER ทักทายทีม → **66/100 C** (ขาด ORDER:/REPORT:) ของจริงต้องแก้

**กฎใหม่ที่ล็อกใน skill order-precheck:** ห้ามส่ง ORDER ที่ยังไม่ให้คะแนน"""

p = pathlib.Path("/tmp/score_msg.json")
p.write_text(json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
r = subprocess.run(["curl", "-sS", "-X", "POST", f"https://discord.com/api/v10/channels/{CH}/messages",
                    "-H", "Authorization: Bot " + tok, "-H", "Content-Type: application/json",
                    "-d", "@" + str(p)], capture_output=True, text=True)
d = json.loads(r.stdout)
print("MSG", d.get("id"), "LEN", len(d.get("content", "")))
