#!/usr/bin/env python3
"""_fire47.py — ปลด glm-4.7-flash ออกจาก zai_engine (Kamin: fired 4.7 -> ใช้ 4.5-flash)"""
import pathlib, re

# 1) zai_engine.py: MODELS เหลือ 4.5 (และ 4.6 สำรองถ้ามีจริง — ตอนนี้ตัดเหลือ 4.5)
p = pathlib.Path("/root/hermes_shared/bin/zai_engine.py")
t = p.read_text(encoding="utf-8")
t = re.sub(r'^MODELS = \[.*\]$', 'MODELS = ["glm-4.5-flash"]', t, flags=re.M)
p.write_text(t, encoding="utf-8")
import ast; ast.parse(t)
print("zai MODELS ->", [l for l in t.splitlines() if l.startswith("MODELS")][0])

# 2) .env: ยืนยัน ZAI_MODEL
e = pathlib.Path("/root/.hermes/.env")
et = e.read_text(encoding="utf-8")
et = re.sub(r"^ZAI_MODEL=.*$", "ZAI_MODEL=glm-4.5-flash", et, flags=re.M)
e.write_text(et, encoding="utf-8")
print("env:", [l for l in et.splitlines() if l.startswith("ZAI_MODEL")])

# 3) อัปเดตเอกสาร: บันทึกว่าปลด 4.7
for f, old, new in [
    ("/root/hermes_shared/ENGINE_MATRIX.md",
     "**สรุป:** `glm-4.7-flash` **ยังใช้งานไม่ได้** — คืนคำตอบว่างทุกครั้ง (ยัง overload) · ตัวที่ใช้งานได้จริงคือ **glm-4.5-flash = JSON ดี / โค้ดอ่อน**",
     "**คำสั่ง Kamin (15:xx): ปลด `glm-4.7-flash` ออกจากระบบแล้ว** (fired) — คืนคำตอบว่างทุกครั้ง (overload) · ใช้ **`glm-4.5-flash` เป็นตัวเดียว** ของที่นั่ง zai (JSON ดี / โค้ดอ่อน)"),
    ("/root/hermes_shared/HIRING_LIST.md",
     "| 7 | **Z.ai GLM-4.7-Flash** | งานเขียนโค้ดสำรอง · agentic coding | **ฟรี ไม่ต้องบัตร** · 15 req/min · ctx 200K | สมัคร z.ai → ส่งคีย์ (ผมไม่เดาคีย์เอง) |",
     "| 7 | **Z.ai GLM-4.5-Flash** (4.7 ถูกปลด) | ตัวสำรองงาน JSON | **ฟรี ไม่ต้องบัตร** · ใช้ได้จริง JSON 5/5 | มีคีย์แล้ว ✅ |"),
]:
    pp = pathlib.Path(f)
    if pp.exists():
        s = pp.read_text(encoding="utf-8")
        if old in s:
            s = s.replace(old, new)
            pp.write_text(s, encoding="utf-8")
            print("updated:", f)
        else:
            print("anchor not found in", f)
