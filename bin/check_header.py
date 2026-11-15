#!/usr/bin/env python3
"""check_header.py — ตรวจว่า header แต่ละช่องไม่เกิน 50 ตัวอักษร (เฉพาะบล็อกบนสุด)
usage: python3 bin/check_header.py orders/x.md [--max 50]
exit 0 = PASS, 1 = FAIL
"""
import re, sys, pathlib

FIELDS = ("ORDER", "TO", "JOB", "DONE", "FORMAT", "REPORT")

def main():
    maxlen = 50
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--max" in sys.argv:
        maxlen = int(sys.argv[sys.argv.index("--max") + 1])
    if not args:
        print("usage: check_header.py <order.md> [--max 50]")
        return 1
    p = pathlib.Path(args[0])
    if not p.exists():
        print(f"FAIL: not found {p}")
        return 1
    raw = p.read_text(encoding="utf-8").splitlines()
    # header = บรรทัดบนสุดจนถึงบรรทัดว่างแรก · หลังจากนั้นเป็น "body" (รายละเอียดยาวได้)
    lines = []
    for ln in raw:
        if not ln.strip():
            break
        lines.append(ln)
    seen, bad = {}, []
    for ln in lines:
        m = re.match(r"^([A-Z]+):\s*(.*)$", ln)
        if not m:
            continue
        k, v = m.group(1), m.group(2).strip()
        if k not in FIELDS:
            continue
        seen.setdefault(k, v)
        if len(v) > maxlen:
            bad.append((k, len(v), v[:60]))
    missing = [f for f in ("ORDER", "TO", "JOB", "DONE") if f not in seen]
    for k, n, v in bad:
        print(f"FAIL: {k} ยาว {n} > {maxlen} — {v}")
    for f in missing:
        print(f"FAIL: ขาดช่อง {f}")
    ok = not bad and not missing
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
