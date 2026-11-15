#!/usr/bin/env python3
"""pick_mode.py — ตัดสินว่า ORDER นี้ควรใช้ single call หรือทีม 3 บท (ตามผลวัด 15 พ.ย. 2026)
กติกา: single เร็ว 2.62 เท่าและได้ผลเท่ากันในงานทั่วไป → ใช้ทีมเฉพาะเมื่องานเสี่ยงต่อความผิดพลาดสูง
usage: python3 bin/pick_mode.py orders/x.md [--explain]
exit 0 = single · 1 = team (ต้องมี WHY ใน ORDER)
"""
import argparse, pathlib, re, sys

RISK = {
    "ตัวเลข/ราคา": r"(ราคา|ต้นทุน|งบ|กำไร|ส่วนลด|ค่าธรรมเนียม|invoice|quotation|ใบเสนอ)",
    "สัญญา/ข้อผูกพัน": r"(สัญญา|ข้อผูกพัน|เงื่อนไข|SLA|ลิขสิทธิ์|กฎหมาย)",
    "ส่งลูกค้า": r"(ลูกค้า|client|customer|ส่งงาน|deliver|พรีเซนต์|ข้อเสนอ)",
    "อ้างอิงภายนอก": r"(อ้างอิง|แหล่งข้อมูล|citation|รายงานวิจัย|เปรียบเทียบ)",
    "โค้ดที่จะรันจริง": r"(deploy|migration|ลบข้อมูล|production|rันจริง)",
}
LIGHT = r"(สรุป|ตอบสั้น|จัดรูปแบบ|แปล|rename|ทดสอบสั้น)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("order")
    ap.add_argument("--explain", action="store_true")
    a = ap.parse_args()
    p = pathlib.Path(a.order)
    t = p.read_text(encoding="utf-8") if p.is_file() else ""

    hits = [k for k, pat in RISK.items() if re.search(pat, t, re.I)]
    light = bool(re.search(LIGHT, t, re.I))
    why = (re.search(r"(?m)^WHY\s*:\s*(.+)$", t) or [None, ""])[1] if re.search(r"(?m)^WHY\s*:\s*(.+)$", t) else ""

    mode = "team" if (len(hits) >= 2 and not light) else "single"
    if mode == "team" and len(why) < 20:
        mode = "single"
        reason = "งานเข้าข่ายเสี่ยง แต่ไม่มี WHY ≥20 ตัวอักษร → ใช้ single (ห้ามใช้ทีมลอย ๆ)"
    elif mode == "team":
        reason = "งานเสี่ยง " + ", ".join(hits) + " + มี WHY"
    else:
        reason = "งานทั่วไป (เร็ว 2.62 เท่า, ผลเท่ากัน)" if not hits else "เสี่ยงน้อย/มี LIGHT"
    if a.explain:
        print(f"ORDER: {a.order}")
        print(f"สัญญาณเสี่ยง: {', '.join(hits) if hits else '-'}")
        print(f"WHY: {len(why)} ตัวอักษร")
        print(f"→ MODE: {mode.upper()} — {reason}")
    else:
        print(mode)
    return 0 if mode == "single" else 1


if __name__ == "__main__":
    sys.exit(main())
