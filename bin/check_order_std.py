#!/usr/bin/env python3
"""check_order_std.py — กฎ ORDER ของ Kamin (16 พ.ย. 2026): ทุก ORDER ต้องมีทั้ง HEADER และ PROGRAM
usage: python3 bin/check_order_std.py orders/x.md
exit 0 = PASS, 1 = FAIL

สิ่งที่ตรวจ:
  1) HEADER 6 ช่อง (ORDER/TO/JOB/DONE/FORMAT/REPORT) อยู่บล็อกบนสุด และทุกค่า <= 50 ตัวอักษร (เรียก check_header.py)
  2) มีหัวข้อ `## PROGRAM` และมี 4 บรรทัดที่ขึ้นต้นด้วย STEPS: / FILES: / DONE: / ROLLBACK:
  3) PROGRAM ต้องไม่ว่าง (แต่ละหัวข้อมีข้อความหลัง :)
"""
import pathlib, re, subprocess, sys

REQ = ("STEPS", "FILES", "DONE", "ROLLBACK")


def main():
    if len(sys.argv) < 2:
        print("usage: check_order_std.py <order.md>")
        return 1
    p = pathlib.Path(sys.argv[1])
    if not p.is_file():
        print(f"FAIL: not found {p}")
        return 1
    text = p.read_text(encoding="utf-8")
    here = pathlib.Path(__file__).resolve().parent
    hdr = subprocess.run([sys.executable, str(here / "check_header.py"), str(p)],
                         capture_output=True, text=True)
    ok = True
    if hdr.returncode != 0:
        ok = False
        print("FAIL header:", (hdr.stdout or hdr.stderr).strip()[:300])

    if not re.search(r"^##\s*PROGRAM\b", text, re.M):
        ok = False
        print("FAIL: ไม่มีหัวข้อ `## PROGRAM` — ต้องมีในทุก ORDER")
    else:
        block = text.split("## PROGRAM", 1)[1]
        for k in REQ:
            m = re.search(rf"^\s*{k}\s*:\s*(\S.*)$", block, re.M)
            if not m:
                ok = False
                print(f"FAIL: PROGRAM ขาด `{k}:` (ต้องมีข้อความหลัง :)")
    print("PASS: ORDER มี HEADER ตามมาตรฐาน + PROGRAM ครบ 4 หัวข้อ" if ok else "FAIL: ORDER ไม่ผ่านมาตรฐาน (ดูบรรทัด FAIL ด้านบน)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
