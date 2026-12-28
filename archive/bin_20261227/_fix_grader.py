#!/usr/bin/env python3
"""_fix_grader.py — แก้บั๊กตัวตัดเกรด: ตัด suffix ของ handoff (--- exit=, log name) และให้ความสำคัญ JSON ก้อนท้าย"""
import pathlib

p = pathlib.Path("/root/hermes_shared/bin/levels11_40.py")
t = p.read_text(encoding="utf-8")

# 1) เพิ่ม clean() และใช้ใน job() ก่อน grade
helper = '''
def clean(t):
    """ตัดของที่ไม่ใช่คำตอบ: suffix ของ handoff, บรรทัด log, reasoning ของ dsh"""
    i = t.find("--- exit=")
    if i > 0:
        t = t[:i]
    lines = [l for l in t.splitlines()
             if not l.startswith("[llm-deepseek") and not l.startswith("dsh: reasoning:")]
    return "\\n".join(lines).strip()

'''
if "def clean(t):" not in t:
    t = t.replace("def job(arg):", helper + "def job(arg):", 1)
    t = t.replace("        txt, wall = H.call(seat, prompt.replace(\"{seat}\", seat))\n        got, total, det = grader(txt)",
                  "        txt, wall = H.call(seat, prompt.replace(\"{seat}\", seat))\n        txt = clean(txt)\n        got, total, det = grader(txt)", 1)

# 2) famE: เลือก JSON ก้อนท้ายก่อน (คำตอบจริงมักอยู่ท้าย)
t = t.replace('for raw in sorted(re.findall(r"\\{.*\\}", t, re.S), key=len, reverse=True):',
              'for raw in list(re.finditer(r"\\{.*?\\}", t, re.S))[::-1]:\n            raw = raw.group(0)')

p.write_text(t, encoding="utf-8")
import ast; ast.parse(t)
print("clean():", "def clean(t):" in t, "| famE last-json:", t.count('finditer'))
