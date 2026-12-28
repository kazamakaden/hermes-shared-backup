#!/usr/bin/env python3
"""_post_mcp_off.py — รายงานการปิด MCP 3 ตัว + ผลตรวจหลังปิด"""
import json, pathlib, subprocess

env = {}
for l in (pathlib.Path("/root/.hermes/.env")).read_text(encoding="utf-8", errors="replace").splitlines():
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
tok = env["DISCORD_BOT_TOKEN"]
CH = "1571003475179868270"

msg = """✅ **ปิด MCP 3 ตัวแล้ว — และของแทนทำงานได้ครบ**

**ทำอะไร**
• backup config ก่อนแก้: config.yaml.bak-20261115-002647 (5,831 bytes)
• ตั้ง enabled: false → supabase · context7 · deepwiki
• ตรวจ YAML ยังอ่านได้: {'supabase': False, 'context7': False, 'deepwiki': False}

**ตรวจหลังปิด (ของแทนยังทำงาน)**
1. docs_local.py → cache hit 2,233 bytes ✅
2. repo_local.py → cache hit 11,053 bytes ✅
3. db_local.py → AFT nexgen cloud · INACTIVE · ap-southeast-1 ✅

**ดิสก์**
• kb ทั้งหมด 28KB · disk 56% (เท่าเดิม ไม่มีของค้าง)
• ไม่ clone repo · แคชมีเพดาน (docs 60KB/ไฟล์ ≤5MB · repo 80KB/repo)

**ผลที่ได้**
คืน ~7,300 tokens/รอบ (ประมาณจาก 49 tools) ที่เคยจ่ายทุกข้อความฟรี ๆ
เหลือ tool ที่โหลดอยู่: terminal · read/write/search · browser · web · skills · cron · discord — ไม่มี MCP แล้ว

**หมายเหตุตรง ๆ**
• tool ของ MCP ยังโชว์ในเซสชันนี้จนกว่า gateway จะรีสตาร์ท — ผมไม่รีสตาร์ทเองเพราะจะตัดบทสนทนานี้
• ข้อมูล Supabase ไม่ได้หาย: โปรเจกต์ยังอยู่ (INACTIVE) เข้าถึงด้วย db_local.py ได้
• ถ้าจะเปิดคืน: คัดลอก backup กลับ หรือเปลี่ยน enabled เป็น true"""

p = pathlib.Path("/tmp/mcpoff.json")
p.write_text(json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
r = subprocess.run(["curl", "-sS", "-X", "POST", f"https://discord.com/api/v10/channels/{CH}/messages",
                    "-H", "Authorization: Bot " + tok, "-H", "Content-Type: application/json",
                    "-d", "@" + str(p)], capture_output=True, text=True).stdout
try:
    d = json.loads(r); print("MSG", d.get("id"), "LEN", len(d.get("content", "")))
except Exception:
    print("raw:", r[:200])
