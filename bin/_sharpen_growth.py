#!/usr/bin/env python3
"""_sharpen_growth.py — ทำ ORDER ของ growth review ให้คมขึ้น (บังคับอ้างตัวเลขจริง + ห้ามเสนอเรื่องไร้สาระ)"""
import pathlib, ast

p = pathlib.Path("/root/hermes_shared/bin/growth_order.py")
t = p.read_text(encoding="utf-8")
start = t.index('    order = f"""# ORDER — GROWTH REVIEW')
end = t.index('    of = BASE / "orders/growth-review.md"')
new = '''    known = (
        "groq ตกงานกฎซ้อน (Level 11-40 89.7%) · dsh ถูกปิดเพราะเป็นตัวจ่ายเงิน · "
        "openrouter ไม่เสถียร (429/คำแปลกหลุด) · gem 429 upstream · "
        "ไม่มีคีย์ Anthropic จึงเทียบ frontier ไม่ได้ · MCP วิจัยยังไม่จบ · "
        "disk 56% · HEAD LEADER เดิมอยู่บน dsh-pro ซึ่งถูกปิดแล้ว"
    )
    order = f"""ORDER
TYPE: research
TO: RESEARCHER
JOB: หา 3 ทางโตที่ทำได้ด้วยของฟรี
FACTS: agents={f['agent_cards']} skills={f['skills']} orders={f['orders_logged']} mcp_rounds={f['mcp_rounds']} disk={f['disk_used_pct']} | {known}
DONE: 3 ข้อ แต่ละข้อมี (ปัญหา+ตัวเลข) -> (action ที่ทำได้จริง) -> (วิธีวัดผล)
FORMAT: 3 บรรทัด ขึ้นต้น "1)" "2)" "3)"
CAP: ห้ามเสนอสิ่งที่ไม่มีใน FACTS ห้ามเสนอเรื่อง disk/cross-training
REPORT: บรรทัดสุดท้าย "ทำก่อน: <ข้อ>"
"""
'''
t = t[:start] + new + t[end:]
p.write_text(t, encoding="utf-8")
ast.parse(t)
print("sharpened:", "ห้ามเสนอเรื่อง disk/cross-training" in t)
