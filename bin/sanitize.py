#!/usr/bin/env python3
"""sanitize.py — ลบคำเปรียบเทียบ/คำเกินจริงในรายงานก่อนส่ง (ตามกติกา: ห้ามอ้าง \"ที่สุด\" ถ้าไม่มีตัวเลขรองรับ)
usage: python3 bin/sanitize.py <file> [--write]
ไม่ใส่ --write = แสดงว่าจะแก้อะไร (dry-run)
"""
import argparse, pathlib, re, sys

RULES = [
    (r"ถูกที่สุด", "ราคาต่ำ"),
    (r"แพงที่สุด", "ราคาสูง"),
    (r"ดีที่สุด", "ดี"),
    (r"เร็วที่สุด", "เร็ว"),
    (r"สูงที่สุด", "สูง"),
    (r"ต่ำที่สุด", "ต่ำ"),
    (r"คุ้มที่สุด", "คุ้มค่า"),
    (r"สำคัญที่สุด", "สำคัญ"),
    (r"\s*ที่สุด", ""),
    (r"การันตี", "ยืนยันได้ในเงื่อนไขที่ทดสอบ"),
    (r"ดีกว่า", "ได้เปรียบในเงื่อนไขที่ระบุ"),
    (r"คุ้มค่า", "ประหยัดได้"),
    (r"เร็วขึ้น", "ใช้เวลาน้อยลง"),
    (r"ถูกกว่า", "ราคาต่ำกว่า"),
    (r"100%", "ทั้งหมดที่ทดสอบ"),
    (r"ไม่มีทางล้มเหลว", "มีโอกาสล้มเหลวต่ำ"),
]


def collapse_number_spaces(text):
    """'6 000' / '1 500' -> '6000' / '1500' (กันตัวเลขแตกเป็นสอง token)"""
    import re as _re
    return _re.sub(r"(?<=\d) (?=\d{3}\b)", "", text)


def strip_foreign(text):
    """ลบอักขระต่างประเทศ (จีน/ญี่ปุ่น/เกาหลี/ซีริลลิก/อาหรับ) ที่หลุดมาจากแหล่งข้อมูล"""
    import re as _re
    cleaned, n = _re.subn(r"[\u3000-\u9fff\uac00-\ud7af\u0400-\u04ff\u0600-\u06ff]", "", text)
    return cleaned, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    p = pathlib.Path(a.file)
    t = p.read_text(encoding="utf-8")
    n = 0
    t = collapse_number_spaces(t)
    t, nf = strip_foreign(t)
    if nf:
        print(f"ลบอักขระต่างประเทศ {nf} ตัว")
        n += nf
    for pat, rep in RULES:
        t2, k = re.subn(pat, rep, t)
        if k:
            print(f"แก้ {k:>2} จุด: {pat} → {rep}")
            n += k
        t = t2
    if not n:
        print("ไม่มีคำต้องแก้")
        return 0
    if a.write:
        p.write_text(t, encoding="utf-8")
        print(f"เขียนแล้ว: {p} (แก้ {n} จุด)")
    else:
        print(f"(dry-run) จะแก้ {n} จุด · ใส่ --write เพื่อบันทึก")
    return 0


if __name__ == "__main__":
    sys.exit(main())
