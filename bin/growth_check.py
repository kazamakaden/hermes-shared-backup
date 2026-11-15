#!/usr/bin/env python3
"""growth_check.py — กันรายงานโต (GROWTH_*.md) อ้างตัวเลขไม่ตรง ledger
usage: python3 bin/growth_check.py [--days 30]
อ่าน M3 จริงจาก growth/ledger.jsonl แล้วเทียบกับตัวเลขที่เขียนใน growth/GROWTH_*.md
exit 0 = ตรงกัน · exit 1 = มีไฟล์ที่อ้างไม่ตรง (พิมพ์คู่ "อ้าง/จริง")
"""
import argparse, json, os, pathlib, re

BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))
LE = BASE / "growth" / "ledger.jsonl"
GD = BASE / "growth"


def ledger_rows():
    if not LE.exists():
        return []
    return [json.loads(l) for l in LE.read_text(encoding="utf-8").splitlines() if l.strip()]


def m3_upto(rows, day):
    """M3 ของ ledger ณ วันนั้น (เทียบกับรายงานที่เขียนวันนั้น ไม่ใช่ของวันนี้)"""
    sub = [r for r in rows if str(r.get("ts", ""))[:10].replace("-", "") <= day]
    if not sub:
        return None, 0
    rw = sum(1 for r in sub if (r.get("attempts") or 0) > 0)
    return rw / len(sub) * 100, len(sub)


def main():
    ap = argparse.ArgumentParser()
    ap.parse_args()
    rows = ledger_rows()
    if not rows:
        print("ไม่มี ledger")
        return 2
    bad = 0
    for f in sorted(GD.glob("GROWTH_*.md")):
        day = f.stem.split("_")[-1]
        m3, n = m3_upto(rows, day)
        if m3 is None:
            continue
        txt = f.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"M3\s*\*{0,2}\s*([\d.]+)\s*%", txt)
        if not m:
            print(f"  {f.name}: ไม่พบตัวเลข M3 (ข้าม)")
            continue
        claimed = float(m.group(1))
        ok = abs(claimed - m3) < 5
        print(f"  {f.name}: อ้าง M3 {claimed:.0f}% · จริง {m3:.0f}% ({n} งาน ณ วันนั้น) → {'OK' if ok else 'MISMATCH'}")
        bad += 0 if ok else 1
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
