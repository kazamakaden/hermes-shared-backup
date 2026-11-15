#!/usr/bin/env python3
"""_fix_foreign.py — เขียน FOREIGN regex ใหม่ทั้งบล็อก (รองรับ CJK/เกาหลี/ญี่ปุ่น/อาหรับ/ฮีบรู/อาร์เมเนีย/ซีริลลิก/โปแลนด์)"""
import pathlib, re

p = pathlib.Path("/root/hermes_shared/bin/check_output.py")
t = p.read_text(encoding="utf-8")
start = t.index("FOREIGN = re.compile(")
end = t.index("COMPARE = re.compile(")
new = (
    "FOREIGN = re.compile(\n"
    '    "[\\u3400-\\u4dbf\\u4e00-\\u9fff\\uf900-\\ufaff"\n'        # CJK
    '    "\\u1100-\\u11ff\\u3130-\\u318f\\uac00-\\ud7af"\n'        # เกาหลี
    '    "\\u3040-\\u30ff\\u31f0-\\u31ff"\n'                      # ญี่ปุ่น
    '    "\\u0600-\\u06ff\\u0750-\\u077f\\u0590-\\u05ff\\u0530-\\u058f"\n'  # อาหรับ/ฮีบรู/อาร์เมเนีย
    '    "\\u0400-\\u04ff\\u0500-\\u052f"\n'                      # ซีริลลิก
    '    "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]"\n'                                # โปแลนด์
    ")\n\n"
)
t = t[:start] + new + t[end:]
p.write_text(t, encoding="utf-8")
import py_compile
py_compile.compile(str(p), doraise=True)
print("check_output.py rewritten + compiles OK")
print(t[start:start+420])
