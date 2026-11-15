#!/usr/bin/env python3
"""mark_dead.py — ทำเครื่องหมาย engine ที่ตายแล้ว (429 quota / invalid key) ให้ถูกข้ามทันที
เหตุผล: เมื่อ gemini หมดโควตา gemini.py จะ retry 429 แล้ว sleep 6s+12s = เสียเวลา ~20s ต่อ call
usage:
  python3 bin/mark_dead.py --engine gemini --reason "429 daily quota"   # เพิ่มเข้า dead list
  python3 bin/mark_dead.py --list                                       # ดูรายการ
  python3 bin/mark_dead.py --clear gemini                               # ปลด (เช่น ขึ้นวันใหม่)
dead list: growth/quota/dead.txt (ถูก merge เข้า skip.txt ทุกครั้งที่ tier_route ทำงาน)
"""
import argparse, datetime, pathlib, sys

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
Q = SH / "growth/quota"
DEAD = Q / "dead.txt"


def today():
    return (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y-%m-%d")


def read_dead():
    if not DEAD.is_file():
        return {}
    out = {}
    for line in DEAD.read_text(encoding="utf-8").splitlines():
        if "|" in line:
            eng, meta = line.split("|", 1)
            out[eng.strip()] = meta.strip()
    return out


def write_dead(d):
    Q.mkdir(parents=True, exist_ok=True)
    DEAD.write_text("\n".join(f"{k}|{v}" for k, v in d.items()) + ("\n" if d else ""), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine")
    ap.add_argument("--reason", default="unknown")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--clear", default="")
    a = ap.parse_args()

    d = read_dead()
    if a.list:
        if not d:
            print("ไม่มี engine ที่ถูกทำเครื่องหมายว่าตาย")
        for k, v in d.items():
            print(f"  {k}: {v}")
        return 0
    if a.clear:
        if d.pop(a.clear, None) is not None:
            write_dead(d)
            print(f"ปลด {a.clear} แล้ว")
        else:
            print(f"{a.clear} ไม่ได้อยู่ใน dead list")
        return 0
    if not a.engine:
        print(__doc__)
        return 2
    d[a.engine] = f"{today()} {a.reason}"
    write_dead(d)
    print(f"mark dead: {a.engine} ({a.reason}) → {DEAD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
