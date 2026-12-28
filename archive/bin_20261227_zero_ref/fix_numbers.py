#!/usr/bin/env python3
"""fix_numbers.py — แก้ตัวเลขที่ไม่มีในแหล่ง (แต่งขึ้น) โดยไม่ลบเนื้อหา
ใช้เมื่อ critic_run ฟ้อง "number not allowed": เปลี่ยนตัวเลขนั้นเป็นข้อความกลาง ๆ
usage: python3 bin/fix_numbers.py <report.md> --nums-file <allowed.txt> [--write] [--placeholder "..."]
exit 0 = ไม่มีตัวเลขเฟื่อน, 1 = แก้แล้วมีจุดแก้, 2 = ยังเหลือหลังแก้
"""
import argparse, pathlib, re, sys

PH = "(ตัวเลขไม่ปรากฏในแหล่ง)"


def allowed(path):
    return {x for x in pathlib.Path(path).read_text(encoding="utf-8").split()}


def find(text, allow):
    """คืนรายการตัวเลขที่ไม่มีในแหล่ง — ยกเว้นเลขลำดับ/เลขหัวข้อ (1-99, 3.1, 4.2)"""
    bad = []
    for m in re.finditer(r"\d+(?:[.,]\d+)*", text):
        tok = m.group(0)
        c = tok.replace(",", "")
        if c in allow:
            continue
        if len(c) <= 2 and c.isdigit():                     # เลขลำดับ 1-99
            continue
        if len(re.sub(r"[.]", "", c)) < 3:                   # ตัวเลขสั้น (เช่น 4.2, 12) ปล่อยผ่าน
            continue
        if re.fullmatch(r"\d{1,2}[.]\d{1,2}", c):            # เลขหัวข้อ 3.1 / 4.2
            line_start = text.rfind("\n", 0, m.start()) + 1
            head = text[line_start:m.start()].strip()
            if head in ("", "#", "##", "###", "-", "*", "•", "|", "(") or head.endswith("#"):
                continue
        bad.append(tok)
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("report")
    ap.add_argument("--nums-file", required=True)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--placeholder", default=PH)
    a = ap.parse_args()

    allow = allowed(a.nums_file)
    p = pathlib.Path(a.report)
    t = p.read_text(encoding="utf-8")
    bad = find(t, allow)
    if not bad:
        print("PASS: ไม่มีตัวเลขที่ไม่มีในแหล่ง")
        return 0
    print(f"พบตัวเลขเฟื่อน {len(bad)} จุด: {sorted(set(bad))[:8]}")
    t2 = t
    for tok in sorted(set(bad), key=len, reverse=True):
        t2 = t2.replace(tok, a.placeholder)
    left = find(t2, allow)
    if not a.write:
        print("(dry-run) ใส่ --write เพื่อแก้")
        return 1
    p.write_text(t2, encoding="utf-8")
    print(f"แก้แล้ว · เหลือ {len(left)} จุด")
    return 1 if not left else 2


if __name__ == "__main__":
    sys.exit(main())
