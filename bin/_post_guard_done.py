#!/usr/bin/env python3
"""_post_guard_done.py — รายงานสถานะ yolo-guard สมบูรณ์ + แนบ YOLO_GUARD.md"""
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

msg = """✅ **yolo-guard สมบูรณ์แล้ว — ยืนยันด้วยการยิง tool จริง**

**ทดสอบสด 7 ข้อ (ไม่ใช่ทดสอบในโค้ด)**
• ssh root@host date → ผ่าน
• ssh root@host "rm -rf /tmp/pLive" → **บล็อก** (ssh-destructive)
• ssh root@host "rm -rf /root/hermes_shared/kbtest" → **บล็อก** (rm-protected)
• echo probe > /root/hermes_shared/x → **บล็อก** (redirect-protected)
• python3 -c "shutil.rmtree('/root/hermes_shared/kbnope')" → **บล็อก** (interp-delete)
• rsync -a --delete /tmp/empty/ /root/hermes_shared/kbnope/ → **บล็อก** (rsync-delete)
• rm -rf /tmp/live_local (ใน sandbox) → ผ่าน

**กฎ 23 ข้อ · ทดสอบในโมดูล 22/22**

**ทีมช่วยหา 2 รอบ (ทั้งหมดถูกปิดแล้ว)**
• รอบ 1 cer(5)+cf(2): unlink · sed -i · perl unlink · python os.remove · cp/echo > · : >
• รอบ 2 cer(3)+groq(3): shutil.rmtree · ruby FileUtils.rm_rf · perl remove_tree · rsync --delete · find -exec shred

**บทเรียนสำคัญ 5 ข้อที่เจอ (เขียนไว้ในไฟล์)**
1. allow-list /tmp ทำให้ ssh rm -rf /tmp ลอด (allow ถูกตรวจก่อนกฎ ssh)
2. merge กฎแบบ "มี id แล้วข้าม" → แก้ pattern ไม่มีผล (เปลี่ยนเป็น upsert)
3. cache กฎใน memory → ต้อง hot-reload ตาม mtime
4. regex [^|;]* หยุดที่ ; → เปลี่ยนเป็น .*
5. capability tools.override ต้องประกาศ + grant ไม่งั้น hook โหลดแต่ไม่มีสิทธิ์

**สถานะระบบ:** approvals.mode=off · plugins.enabled=[yolo-guard] · granted=[tools.override] · capability check = allow"""

p = pathlib.Path("/tmp/gd.json")
p.write_text(json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
r1 = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                     "-H", "Content-Type: application/json", "-d", "@" + str(p)], capture_output=True, text=True).stdout
try:
    print("MSG1", json.loads(r1).get("id"))
except Exception:
    print("raw:", r1[:200]); raise SystemExit(1)

r2 = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                     "-F", "content=YOLO_GUARD.md — สถานะสมบูรณ์ + กฎ 23 ข้อ + บทเรียน",
                     "-F", "files[0]=@" + str(BASE / "YOLO_GUARD.md")], capture_output=True, text=True).stdout
try:
    d = json.loads(r2); print("MSG2", d.get("id"), [(a["filename"], a["size"]) for a in d.get("attachments", [])])
except Exception:
    print("raw2:", r2[:200])
