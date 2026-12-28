#!/usr/bin/env python3
"""_post_tools_swap.py — โพสต์สรุปการย้าย MCP -> tool ในเครื่อง + แนบ registry"""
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

msg = """🧰 **ย้าย MCP → tool ในเครื่อง (ทดสอบจริงแล้ว) ทำงานต่อได้แม้ไม่มี MCP**

**สร้าง 3 tool แทน 3 MCP**
1. `bin/docs_local.py` แทน **context7** → ทดสอบจริง: fastapi dependency injection = 2,233 bytes เนื้อหาจริง
2. `bin/repo_local.py` แทน **deepwiki** → ทดสอบจริง: modelcontextprotocol/servers = 11,019 bytes (README + รายชื่อไฟล์) · **ไม่ clone repo = ไม่กินดิสก์**
3. `bin/db_local.py` แทน **supabase** → ทดสอบจริง: คืน project list ผ่าน Management API (ใช้ SUPABASE_ACCESS_TOKEN ที่มีใน .env)

**ข้อมูลไม่หาย**
• Supabase project plsevkiwvivrqjjuuvgn (AFT nexgen cloud) สถานะ INACTIVE — ข้อมูลยังอยู่ที่ Supabase ไม่ถูกลบเมื่อถอด MCP
• เข้าถึงได้ด้วย db_local.py หรือ REST/SQL ตรง

**คุมดิสก์ (ตามกฎพี่)**
• kb/docs ≤60KB/ไฟล์ · รวม ≤5MB (ลบเก่าสุดอัตโนมัติ)
• kb/repo ≤80KB/repo · ไม่ clone
• ใช้จริงตอนนี้ 28KB ทั้งหมด

**ค่า token ที่ประหยัดได้ (ประมาณ)**
MCP 3 ตัว = 49 tools (supabase 36 · deepwiki 7 · context7 6) ≈ 7,300 tokens/รอบ ที่จ่ายทุกข้อความแม้ไม่ใช้
(เป็นการประมาณจากการนับ tool ไม่ใช่การวัด byte สคีมาทั้งก้อน)

**เหลือขั้นเดียว: ปิด 3 บรรทัดใน config**
mcp_servers: supabase / context7 / deepwiki → enabled: false
ผมไม​่แก้ mcp config เองตามกฎระบบ — พี่สั่งคำเดียว "ปิดเลย" ผมทำทันที (มี backup ก่อนแก้)"""

p = pathlib.Path("/tmp/tools_msg.json")
p.write_text(json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}}, ensure_ascii=False), encoding="utf-8")
r1 = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                     "-H", "Content-Type: application/json", "-d", "@" + str(p)], capture_output=True, text=True).stdout
try:
    d1 = json.loads(r1); print("MSG1", d1.get("id"), "LEN", len(d1.get("content", "")))
except Exception:
    print("raw:", r1[:200]); raise SystemExit(1)

r2 = subprocess.run(["curl", "-sS", "-X", "POST", API, "-H", "Authorization: Bot " + tok,
                     "-F", "content=TOOLS_REGISTRY.md — วิธีทำงานหลังถอด MCP",
                     "-F", "files[0]=@" + str(BASE / "TOOLS_REGISTRY.md")], capture_output=True, text=True).stdout
try:
    d2 = json.loads(r2); print("MSG2", d2.get("id"), [(a["filename"], a["size"]) for a in d2.get("attachments", [])])
except Exception:
    print("raw2:", r2[:200])
