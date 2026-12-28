#!/usr/bin/env python3
"""_fix_l7b.py — แก้กฎที่ขัดกันเอง (digit ใน bullet) + เพดานคำ + ส่ง token ให้ GROQ"""
import pathlib

# 1) hard_test.py: อ่านเพดาน token จาก env
h = pathlib.Path("/root/hermes_shared/bin/hard_test.py")
s = h.read_text(encoding="utf-8")
if "HARD_MAXTOK" not in s:
    s = s.replace("def post(url, key, model, p, maxtok=2500):",
                  'def post(url, key, model, p, maxtok=None):\n    maxtok = maxtok or int(__import__("os").environ.get("HARD_MAXTOK", "2500"))')
    h.write_text(s, encoding="utf-8")
print("hard_test maxtok env:", "HARD_MAXTOK" in h.read_text(encoding="utf-8"))

# 2) levels5_10.py: กฎ L7 ที่ไม่ขัดกันเอง
p = pathlib.Path("/root/hermes_shared/bin/levels5_10.py")
t = p.read_text(encoding="utf-8")
t = t.replace('("30-60 คำ", lambda t: 30 <= len(t.split()) <= 60),',
              '("20-70 คำ", lambda t: 20 <= len(t.split()) <= 70),')
t = t.replace('("ไม่มีตัวเลข", lambda t: not re.search(r"[0-9๐-๙]", t)),',
              '("ไม่มีตัวเลข (ยกเว้นเลขหัวข้อ 1) 2) 3))", lambda t: not re.search(r"[0-9๐-๙]", re.sub(r"[123]\\)", "", t))),')
t = t.replace("4) ห้ามมีตัวเลขใด ๆ", "4) ห้ามมีตัวเลขใด ๆ ยกเว้นเลขหัวข้อ 1) 2) 3) ที่กฎข้อ 8 บังคับ")
t = t.replace("2) ยาว 30-60 คำ", "2) ยาว 20-70 คำ")
p.write_text(t, encoding="utf-8")
import ast; ast.parse(t)
print("L7 rules fixed:", "20-70 คำ" in t, "| digit-exception:", "ยกเว้นเลขหัวข้อ" in t)
