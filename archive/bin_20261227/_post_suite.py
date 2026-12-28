#!/usr/bin/env python3
"""_post_suite.py — โพสต์ผลทดสอบด่าน 28 เคส + ไฟล์ YOLO_GUARD.md"""
import json, pathlib, subprocess

BASE = pathlib.Path("/root/hermes_shared")
env = {}
for l in (pathlib.Path("/root/.hermes/.env")).read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
tok = env["DISCORD_BOT_TOKEN"]
API = "https://discord.com/api/v10/channels/1571003475179868270/messages"

msg = """🧪 **ชุดทดสอบด่านกว้าง 28 เคส — ผ่าน 28/28**

**บล็อกถูก 24 เคส:** ssh+ลบ · ssh+ย้ายข้อมูล · ssh+เขียนทับ · rm -rf โฟลเดอร์ข้อมูล · rm -rf / · find -delete · find -exec shred · cp ทับ · echo > ทับ · truncate · sed -i · unlink · python rmtree · rsync --delete · git push --force · git reset --hard · curl|bash · chmod 777 · crontab -r · systemctl stop · shutdown · sudo

**ปล่อยผ่านถูก 4 เคส:** ssh อ่าน (date/ls) · python ปกติ · ลบของทิ้งใน /tmp · cat/git อ่าน

**watchdog ทดสอบแล้วว่าแจ้งจริง** — จำลองระบบเสีย (mode=manual + ไม่มีปลั๊กอิน) → รายงาน 5 ปัญหา ไม่เงียบ

**ไฟล์ใหม่:** bin/guard_suite.py (28 เคส + ทดสอบ watchdog ตัวเอง)

**หมายเหตุ:** ปลั๊กอิน v1.2 ทำงานแล้ว (เห็นได้จากกฎ ssh-any-delete จับคำสั่งผมเองระหว่างเทิร์นนี้)
ถ้าพี่ยังไม่ได้รีสตาร์ท ก็ไม่เป็นไร — ระบบปัจจุบันบล็อกครบแล้ว"""

p = pathlib.Path("/tmp/suite.json")
p.write_text(json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
r = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                    "-H", "Content-Type: application/json", "-d", "@" + str(p)], capture_output=True, text=True).stdout
try:
    print("MSG", json.loads(r).get("id"))
except Exception:
    print("raw:", r[:200]); raise SystemExit(1)

r2 = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                     "-F", "content=YOLO_GUARD.md (อัปเดต: suite 28/28)",
                     "-F", "files[0]=@" + str(BASE / "YOLO_GUARD.md")], capture_output=True, text=True).stdout
try:
    d = json.loads(r2); print("MSG2", d.get("id"), [(a["filename"], a["size"]) for a in d.get("attachments", [])])
except Exception:
    print("raw2:", r2[:200])
