#!/usr/bin/env python3
"""seat_gate.py — บังคับกฎ "1 call เป็นค่าเริ่มต้น": ORDER ที่ใช้หลายที่นั่งต้องมีเหตุผล
usage: python3 bin/seat_gate.py <order.md> [--max-seats 1]
กติกา:
  - นับจำนวนที่นั่งจากช่อง TO (คั่นด้วย , หรือ /)
  - ถ้าเกิน --max-seats ต้องมี WHY (หรือ JUSTIFY) ที่ระบุเหตุผลอย่างน้อย 20 ตัวอักษร
  - ถ้าเป็น kind deepresearch/code ปกติ = 1 ที่นั่ง
exit 0 = ผ่าน, 1 = ต้องแก้ ORDER
"""
import argparse, pathlib, re, sys

SEATS = {"PLANNER", "CODER", "WORKER", "ADVISOR", "RESEARCHER", "WRITER", "SANDBOX", "GROQ", "IMAGE", "GOOGLE", "BRAVE"}


def parse(path):
    d = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            break  # header block เท่านั้น
        m = re.match(r"^([A-Z_]{2,12})\s*:\s*(.+)$", line)
        if m and m.group(1) not in d:
            d[m.group(1)] = m.group(2).strip()
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("order")
    ap.add_argument("--max-seats", type=int, default=1)
    a = ap.parse_args()

    p = pathlib.Path(a.order)
    if not p.exists():
        print(f"FAIL: not found {p}")
        return 2
    h = parse(p)
    to = h.get("TO", "")
    seats = [s for s in re.split(r"[,/+>&]", to.upper()) if s.strip() in SEATS]
    n = max(len(seats), 1)
    why = (h.get("WHY") or h.get("JUSTIFY") or "").strip()

    ok = True
    print(f"TO: {to or '-'} → {n} ที่นั่ง")
    if n > a.max_seats:
        if len(why) >= 20:
            print(f"ALLOW: หลายที่นั่ง แต่มีเหตุผล ({len(why)} ตัวอักษร)")
        else:
            print(f"FAIL: ใช้ {n} ที่นั่ง แต่ไม่มี WHY ที่อธิบายเหตุผล (ต้อง ≥20 ตัวอักษร)")
            print("      เหตุผลที่อนุญาตมี 3 แบบ: แยก context/สิทธิ์ · งานขนานจริง · specialization ที่วัดได้")
            ok = False
    else:
        print("PASS: 1 ที่นั่ง (ค่าเริ่มต้น)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
