#!/usr/bin/env python3
"""order_score.py — ให้คะแนน ORDER ก่อนส่งงาน (คิดก่อนทำ)
usage: python3 bin/order_score.py <order.md> [--json]
คะแนน 100: ฟิลด์ครบ 30 · header <=50 15 · DONE วัดได้ 15 · FORMAT มีตัวอย่าง/ลิมิต 15
            FACTS มีตัวเลข 10 · CAP ห้ามอะไร 10 · ความยาว <=1 หน้า 5
เกรด: A >=85 ส่งได้ · B 70-84 ส่งได้แต่แก้ตามจุด · C 50-69 แก้ก่อน · D <50 ห้ามส่ง
"""
import json, pathlib, re, sys

FIELDS = ["ORDER", "TYPE", "TO", "JOB", "DONE", "FORMAT", "REPORT"]
LIMIT = 50

def parse(txt):
    d = {}
    for line in txt.splitlines():
        m = re.match(r"^\s*([A-Z_]{2,12})\s*:\s*(.*)$", line)
        if m:
            d.setdefault(m.group(1), m.group(2).strip())
    return d

def score(path):
    p = pathlib.Path(path)
    txt = p.read_text(encoding="utf-8", errors="replace")
    d = parse(txt)
    pts, notes = {}, []

    have = [f for f in FIELDS if d.get(f)]
    pts["fields"] = round(30 * len(have) / len(FIELDS))
    miss = [f for f in FIELDS if not d.get(f)]
    if miss:
        notes.append(f"ขาดฟิลด์: {', '.join(miss)}")

    long_fields = [f for f in have if len(d[f]) > LIMIT]
    pts["header"] = 15 if not long_fields else max(0, 15 - 5 * len(long_fields))
    for f in long_fields:
        notes.append(f"{f} ยาว {len(d[f])} > {LIMIT}")

    done = d.get("DONE", "")
    pts["done"] = 15 if re.search(r"\d|exit|บรรทัด|ข้อ|รายการ|ไฟล์", done) else 0
    if not pts["done"]:
        notes.append("DONE วัดไม่ได้ (ใส่จำนวน/บรรทัด/exit)")

    fmt = d.get("FORMAT", "")
    pts["format"] = 15 if re.search(r"\d|ขึ้นต้น|bullet|JSON|ตาราง|บรรทัด|\(", fmt) else 0
    if not pts["format"]:
        notes.append("FORMAT ไม่มีลิมิต/ตัวอย่าง")

    facts = d.get("FACTS", "")
    pts["facts"] = 10 if re.search(r"\d", facts) else 0
    if not pts["facts"]:
        notes.append("FACTS ไม่มีตัวเลขให้อ้าง")

    cap = d.get("CAP", "")
    pts["cap"] = 10 if re.search(r"ห้าม|ไม่ต้อง|ต้องไม่|no ", cap) else 0
    if not pts["cap"]:
        notes.append("CAP ไม่ได้ระบุสิ่งที่ห้าม")

    lines = len([l for l in txt.splitlines() if l.strip()])
    pts["size"] = 5 if lines <= 40 else 0
    if not pts["size"]:
        notes.append(f"ORDER ยาว {lines} บรรทัด (>40 = เกิน 1 หน้า)")

    total = sum(pts.values())
    grade = "A" if total >= 85 else "B" if total >= 70 else "C" if total >= 50 else "D"
    verdict = {"A": "ส่งได้", "B": "ส่งได้ แต่แก้ตามจุดที่บอก", "C": "แก้ก่อนส่ง", "D": "ห้ามส่ง"}[grade]
    return {"file": str(p), "total": total, "grade": grade, "verdict": verdict, "parts": pts, "fix": notes}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    res = [score(a) for a in sys.argv[1:] if not a.startswith("--")]
    if "--json" in sys.argv:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        for r in res:
            print(f"{r['file']}: {r['total']}/100 · {r['grade']} → {r['verdict']}")
            print("  parts:", " ".join(f"{k}={v}" for k, v in r["parts"].items()))
            for n in r["fix"]:
                print("  - ", n)
    hard = [r for r in res if r["total"] < 50]
    sys.exit(6 if hard else 0)
