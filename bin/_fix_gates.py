#!/usr/bin/env python3
"""_fix_gates.py — (1) เพิ่มชุดอักษรที่ check_output เคยพลาด (เกาหลี/ญี่ปุ่น/อาหรับ) (2) แก้ hard_test4 ให้ format ได้"""
import pathlib, re

# ---------- 1) check_output.py: ขยาย FOREIGN ----------
p = pathlib.Path("/root/hermes_shared/bin/check_output.py")
t = p.read_text(encoding="utf-8")
extra = (
    '    "[\\u1100-\\u11ff\\u3130-\\u318f\\uac00-\\ud7af"'      # เกาหลี (จาโม + พยางค์)
    '\\u3040-\\u30ff\\u31f0-\\u31ff'                            # ญี่ปุ่น (ฮิรางานะ/คาตาคานะ)
    '\\u0600-\\u06ff\\u0750-\\u077f'                            # อาหรับ
    '\\u0590-\\u05ff'                                          # ฮีบรู
    '\\u0530-\\u058f"'                                         # อาร์เมเนีย
)
# แทรกต่อจากบรรทัด regex เดิม
m = re.search(r'FOREIGN = re\.compile\(\n(?:.*\n)*?\)\n', t)
if m and "\\uac00" not in t:
    block = m.group(0)
    newblock = block.rstrip()[:-1] + "\n" + extra + "\n)\n"
    t = t.replace(block, newblock, 1)
    p.write_text(t, encoding="utf-8")
print("check_output has hangul:", "\\uac00" in p.read_text(encoding="utf-8"))

# ---------- 2) hard_test4.py: ใช้ replace แทน format ----------
h = pathlib.Path("/root/hermes_shared/bin/hard_test4.py")
s = h.read_text(encoding="utf-8")
s = s.replace("{{", "{").replace("}}", "}")
s = s.replace("SPEC.format(seat=seat)", 'SPEC.replace("{seat}", seat)')
h.write_text(s, encoding="utf-8")
print("hard_test4 fixed:", 'SPEC.replace("{seat}", seat)' in s)
