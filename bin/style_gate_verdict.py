#!/usr/bin/env python3
"""style_gate_verdict.py — ตัดสินจากข้อมูลจริงว่า gate สไตล์ยังควรอยู่หรือลบ
อ่าน growth/style_gate.jsonl (ที่ gate.sh เขียนทุกครั้งที่ถูกเรียก)
หลัก: ถ้าเรียก ≥5 ครั้งในรอบ 7 วัน และไม่เคย FAIL เลย → แนะนำลบ (ไม่ช่วยจับอะไร)
usage: python3 bin/style_gate_verdict.py [--days 7]
"""
import argparse, datetime, json, pathlib, sys

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
LOG = SH / "growth" / "style_gate.jsonl"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    a = ap.parse_args()
    if not LOG.is_file():
        print("ยังไม่มีการเรียก gate เลย → ตัดสินไม่ได้ (ให้ใช้ต่ออีกรอบ)")
        return 0
    cut = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=a.days)
    runs = fails = 0
    recent = []
    for line in LOG.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            d = json.loads(line)
        except Exception:
            continue
        try:
            ts = datetime.datetime.fromisoformat(d["ts"])
        except Exception:
            continue
        if ts < cut:
            continue
        runs += 1
        if d.get("rc"):
            fails += 1
            recent.append(d.get("src", "?"))
    print(f"รอบ {a.days} วัน: เรียก {runs} ครั้ง · ตรวจเจอ {fails} ครั้ง")
    if runs == 0:
        print("VERDICT: ยังไม่มีข้อมูล — ยืดเวลาแล้ววัดใหม่")
    elif fails == 0 and runs >= 5:
        print("VERDICT: ลบได้ (ไม่เคยจับอะไรได้เลย) — ลบ bin/check_style_th.py + ถอดออกจาก gate.sh")
    else:
        print(f"VERDICT: เก็บไว้ (จับได้ {fails}/{runs} ครั้ง)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
