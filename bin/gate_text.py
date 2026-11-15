#!/usr/bin/env python3
"""gate_text.py — ตรวจ "ของเพี้ยน" ก่อนปล่อยเป็นคำตอบ (ใช้กับทุก engine)
ปัญหาเดิม: research.py ตกลงที่ openrouter แล้วส่งข้อความเพี้ยน (อักษรจีนซ้ำ ๆ) ออกมาเป็นรายงาน
usage: python3 bin/gate_text.py <file> [--min 80]
exit 0 = ข้อความใช้ได้ · 1 = เพี้ยน/สั้นเกิน (ห้ามใช้)
"""
import argparse, pathlib, re, sys


def degenerate(text, min_len=80):
    reasons = []
    if len(text.strip()) < min_len:
        reasons.append(f"สั้นเกิน ({len(text.strip())} < {min_len})")
    cjk = len(re.findall(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]", text))
    if cjk > 10:
        reasons.append(f"อักขระ CJK {cjk} ตัว (ไม่ควรมีในงานไทย/อังกฤษ)")
    # ซ้ำ ๆ: n-gram 2-4 ตัวอักษรที่เกิดติดกันเกิน 4 ครั้ง (ยกเว้นเส้นคั่น markdown ล้วน ๆ)
    for m in re.finditer(r"(.{2,4})\1{3,}", text):
        unit = m.group(1)
        if re.search(r"[A-Za-z\u0e00-\u0e7f0-9]", unit):
            reasons.append("มีข้อความซ้ำติดกัน (repetition collapse)")
            break
    # replacement/control chars
    bad = len(re.findall(r"[\ufffd\x00-\x08\x0b\x0c\x0e-\x1f]", text))
    if bad > 0:
        reasons.append(f"อักขระเสีย {bad} ตัว")
    # สัดส่วนตัวอักษรไทย/ละติน
    letters = len(re.findall(r"[A-Za-z\u0e00-\u0e7f]", text))
    if letters < len(text) * 0.25:
        reasons.append(f"สัดส่วนตัวอักษรไทย/อังกฤษต่ำ ({letters}/{len(text)})")
    return reasons


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--min", type=int, default=80)
    a = ap.parse_args()
    p = pathlib.Path(a.file)
    if not p.is_file():
        print(f"FAIL: not found {p}")
        return 2
    r = degenerate(p.read_text(encoding="utf-8", errors="replace"), a.min)
    if r:
        print("FAIL: " + " · ".join(r))
        return 1
    print("PASS: ข้อความปกติ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
