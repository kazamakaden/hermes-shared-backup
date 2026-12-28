#!/usr/bin/env python3
"""_fix_agentic.py — แก้ T6 (ไม่ให้คำตอบในคำถาม) + ลบคำต่างประเทศ"""
import pathlib, ast, re
p = pathlib.Path("/root/hermes_shared/bin/agentic_long.py")
t = p.read_text(encoding="utf-8")
old = ' ("T6", "ตอบ JSON เท่านั้น: tổng → {\\"total\\":425,\\"discounted\\":382.5,\\"count\\":1,\\"new_total\\":925,\\"diff\\":542.5}", -1.0),'
new = ' ("T6", "ตอบ JSON เท่านั้น โดยใช้ค่าที่คุณคำนวณไว้ใน T1-T5: มีคีย์ total, discounted, count, new_total, diff", -1.0),'
if old in t:
    t = t.replace(old, new)
else:
    t = re.sub(r'\("T6", "[^"]*", -1\.0\)', '"PLACEHOLDER"', t)
    t = t.replace('"PLACEHOLDER"', '("T6", "ตอบ JSON เท่านั้น โดยใช้ค่าที่คุณคำนวณไว้ใน T1-T5: มีคีย์ total, discounted, count, new_total, diff", -1.0)')
p.write_text(t, encoding="utf-8")
ast.parse(t)
print("T6 fixed:", "คีย์ total" in t, "| foreign chars:", bool(re.search(r"[\u0100-\u024f\u3000-\u9fff]", t)))
