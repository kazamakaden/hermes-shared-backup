#!/usr/bin/env python3
"""_fix_l7.py — แก้ Level 7: (1) คำตอบว่างต้องได้ 0 (2) ตัด reasoning ของ dsh (3) เพิ่ม token ให้ GROQ (4) ห้ามอธิบาย"""
import pathlib

p = pathlib.Path("/root/hermes_shared/bin/levels5_10.py")
t = p.read_text(encoding="utf-8")

# 1) ห้ามแสดงความคิดใน prompt L7
t = t.replace("ตอบเฉพาะข้อความ", "ตอบเฉพาะข้อความ ห้ามอธิบาย ห้ามแสดงความคิด ห้ามมีบรรทัดอื่นนอกจากข้อความที่ขอ")

# 2) extract_answer + คำตอบสั้น/ว่าง = 0
helper = '''
def extract_answer(txt):
    """ตัด reasoning preamble ของ dsh และเลือกเฉพาะส่วนคำตอบจริง"""
    t = re.sub(r"(?m)^\\[llm-deepseek[^\\n]*\\n", "", txt)
    i = t.rfind("สรุป:")
    if i > 0:
        t = t[i:]
    t = re.sub(r"(?m)^--- exit=.*$", "", t)
    t = re.sub(r"(?m)^dsh: reasoning:.*$", "", t)
    return t.strip()


def grade(level, txt):
'''
t = t.replace("\ndef grade(level, txt):\n", helper, 1)

old7 = '''    if level == 7:
        body = txt.strip()
        body = re.sub(r"^```.*\\n|```$", "", body, flags=re.M)
        got = sum(1 for _, f in L7_RULES if f(body))
        det = [n for n, f in L7_RULES if not f(body)]
        return got, len(L7_RULES), det'''
new7 = '''    if level == 7:
        body = extract_answer(txt)
        body = re.sub(r"^```.*\\n|```$", "", body, flags=re.M).strip()
        if len(body) < 20:                     # ว่าง/สั้นเกิน = 0 (ไม่ให้เครดิตกฎเชิงลบฟรี)
            return 0, len(L7_RULES), ["คำตอบว่างหรือสั้นเกิน"]
        got = sum(1 for _, f in L7_RULES if f(body))
        det = [n for n, f in L7_RULES if not f(body)]
        return got, len(L7_RULES), det'''
assert old7 in t
t = t.replace(old7, new7, 1)

# 3) token: ให้ GROQ พอสำหรับงานกฎเยอะ
t = t.replace('                txt, wall = H.call(seat, p)', '''                if lv in (7, 9):
                    import os
                    os.environ["HARD_MAXTOK"] = "4000"
                txt, wall = H.call(seat, p)''')

p.write_text(t, encoding="utf-8")
print("patched:", "extract_answer" in t, "| short=0:", "คำตอบว่างหรือสั้นเกิน" in t)
