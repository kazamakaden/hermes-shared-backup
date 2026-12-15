#!/usr/bin/env python3
"""check_header.py — validate a SHORT HEADER order before it is dispatched.

Every field value must fit in `--max` characters (default 50). Missing ORDER/TO/JOB/DONE fails too.
usage: python3 check_header.py orders/<slug>.md [--max 50]
exit 0 = PASS, 1 = FAIL (prints the offending field and its length)
"""
import re
import sys
import pathlib

FIELDS = ("ORDER", "TO", "JOB", "DONE", "FORMAT", "REPORT")
REQUIRED = ("ORDER", "TO", "JOB", "DONE")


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
    seen, bad = {}, []
    for ln in p.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^([A-Z]+):\s*(.*)$", ln)
        if not m:
            continue
        key, val = m.group(1), m.group(2).strip()
        if key not in FIELDS:
            continue
        seen.setdefault(key, val)
        if len(val) > maxlen:
            bad.append((key, len(val), val[:60]))
    missing = [f for f in REQUIRED if f not in seen]
    for key, n, val in bad:
        print(f"FAIL: {key} ยาว {n} > {maxlen} — {val}")
    for f in missing:
        print(f"FAIL: ขาดช่อง {f}")
    ok = not bad and not missing
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
