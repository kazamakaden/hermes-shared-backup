#!/usr/bin/env python3
"""_fix_l1140.py — ทำให้ levels11_40 ทนทาน: task ที่พังต้องไม่ฆ่าทั้งรอบ + log ลงไฟล์"""
import pathlib, re

p = pathlib.Path("/root/hermes_shared/bin/levels11_40.py")
t = p.read_text(encoding="utf-8")

old = '''def job(arg):
    level, seat = arg
    fam, prompt, grader = build(level)
    txt, wall = H.call(seat, prompt.replace("{seat}", seat))
    got, total, det = grader(txt)
    return {"level": level, "fam": fam, "seat": seat, "got": got, "total": total,
            "pct": got / total * 100 if total else 0, "wall": wall, "chars": len(txt), "det": det[:3]}'''
new = '''def job(arg):
    level, seat = arg
    fam = CYCLE[(level - 11) % len(CYCLE)]
    try:
        fam, prompt, grader = build(level)
        txt, wall = H.call(seat, prompt.replace("{seat}", seat))
        got, total, det = grader(txt)
        return {"level": level, "fam": fam, "seat": seat, "got": got, "total": total,
                "pct": got / total * 100 if total else 0, "wall": wall, "chars": len(txt), "det": det[:3]}
    except Exception as e:
        return {"level": level, "fam": fam, "seat": seat, "got": 0, "total": 1,
                "pct": 0.0, "wall": 0.0, "chars": 0, "det": [f"ERROR {type(e).__name__}: {str(e)[:120]}"]}'''
assert old in t, "job pattern not found"
t = t.replace(old, new, 1)
p.write_text(t, encoding="utf-8")
import ast; ast.parse(t)
print("patched job with try/except | syntax OK")
