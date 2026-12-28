#!/usr/bin/env python3
"""check_lang.py — ตรวจว่าข้อความไม่มีอักษรภาษาอื่นหลุดปน (จีน/ญี่ปุ่น/เกาหลี/รัสเซีย/อาหรับ/ฮีบรู)
usage: check_lang.py "ข้อความ"  |  check_lang.py --file path  |  ... | check_lang.py   (stdin)
PASS = exit 0 · FAIL = exit 1 พร้อมบอกตำแหน่งตัวอักษร"""
import re, sys

BAD = {
    "จีน": re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]+"),
    "ญี่ปุ่น": re.compile(r"[\u3040-\u30ff]+"),
    "เกาหลี": re.compile(r"[\uac00-\ud7af\u1100-\u11ff]+"),
    "รัสเซีย": re.compile(r"[\u0400-\u04ff]+"),
    "อาหรับ": re.compile(r"[\u0600-\u06ff]+"),
    "ฮีบรู": re.compile(r"[\u0590-\u05ff]+"),
}


def main():
    a = sys.argv[1:]
    if a and a[0] == "--file" and len(a) > 1:
        txt = open(a[1], encoding="utf-8", errors="replace").read()
    elif a:
        txt = " ".join(a)
    else:
        txt = sys.stdin.read()
    hits = []
    for name, rx in BAD.items():
        for m in rx.finditer(txt):
            s = max(0, m.start() - 8)
            hits.append(f"{name}: '{txt[s:m.end() + 8]}'".replace("\n", " "))
    if hits:
        print("FAIL — พบอักษรต่างภาษา", len(hits), "จุด")
        for h in hits[:20]:
            print("  •", h)
        return 1
    print("PASS — ไทย/อังกฤษเท่านั้น")
    return 0


if __name__ == "__main__":
    sys.exit(main())
