#!/usr/bin/env python3
"""_post_yolo_guard.py — โพสต์สรุปการติดตั้ง yolo-guard + เปิด yolo"""
import json, pathlib, subprocess

BASE = pathlib.Path("/root/hermes_shared")
env = {}
for l in (pathlib.Path("/root/.hermes/.env")).read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
tok = env["DISCORD_BOT_TOKEN"]
CH = "1571003475179868270"
API = f"https://discord.api/v10"  # placeholder (ไม่ใช้)
API = f"https://discord.com/api/v10/channels/{CH}/messages"

msg = """🛡️ **YOLO แบบไม่พัง — ติดตั้งเสร็จ ตามที่พี่อนุญาต**

**หลักคิด: เปิดไม่ถาม + มีด่านตัดคำสั่งที่กู้คืนไม่ได้**

**ติดตั้ง 2 อย่างคู่กัน**
1. `approvals.mode: "off"` — ตรวจด้วย CLI แล้วได้ `off`
2. plugin **`yolo-guard`** — `hermes plugins list` แสดง enabled (source: user) · hook `pre_tool_call` บล็อกก่อนคำสั่งรัน

**บล็อก 12 กฎ (สำคัญสุด)**
• `rm -rf` ไป /, /root, /root/hermes_shared, /shared, /root/.hermes, /etc, /usr, /var, /home
• `ssh …` ทั้งหมด (ออกจาก sandbox ไป host) ← ด่านที่สำคัญที่สุด
• `crontab -e/-r` (อ่าน `-l` ได้) · `systemctl stop/disable/mask`
• `curl|wget … | sh` · `git push --force / reset --hard / clean -f`
• `sudo` · `chmod 777` · `mkfs/fdisk/shred` · `shutdown/reboot`
• เขียนทับ `.env`, `config.yaml`, `authorized_keys`, path ระบบ

**ยังทำได้ปกติ:** rm -rf /tmp · crontab -l · python3 · curl API · git ปกติ · เขียนไฟล์ใน hermes_shared

**ทดสอบจริง 11 เคส → ผ่าน 11/11**
(ก่อนแก้ได้ 10/11 เพราะกฎ crontab กว้างเกินจนบล็อก `crontab -l` — แก้เป็น `crontab -(e|r)` แล้วผ่าน)

**ต้องรีสตาร์ท gateway 1 ครั้ง** ให้ทั้ง yolo + guard มีผลพร้อมกัน (ไม่มีช่วงที่ยolo เปิดแต่ guard ยังไม่ทำงาน)
ยังไม่รีสตาร์ทเองเพราะจะตัดบทสนทนานี้ — พี่สั่งคำเดียว "รีสตาร์ท"

**ถอนง่าย:** `/approvals manual` · `YOLO_GUARD_OFF=1` ชั่วคราว · หรือคืน `config.yaml.bak-20261115-003905`"""

p = pathlib.Path("/tmp/yg.json")
p.write_text(json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
r1 = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                     "-H", "Content-Type: application/json", "-d", "@" + str(p)], capture_output=True, text=True).stdout
try:
    d1 = json.loads(r1); print("MSG1", d1.get("id"), "LEN", len(d1.get("content", "")))
except Exception:
    print("raw:", r1[:200]); raise SystemExit(1)

r2 = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                     "-F", "content=YOLO_GUARD.md — กติกา/ข้อยกเว้น/วิธีถอน",
                     "-F", "files[0]=@" + str(BASE / "YOLO_GUARD.md")], capture_output=True, text=True).stdout
try:
    d2 = json.loads(r2); print("MSG2", d2.get("id"), [(a["filename"], a["size"]) for a in d2.get("attachments", [])])
except Exception:
    print("raw2:", r2[:200])
