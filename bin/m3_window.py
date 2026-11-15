#!/usr/bin/env python3
"""m3_window.py — วัด M3 (rework rate) แบบแบ่งหน้าต่าง ก่อน/หลัง cutoff
usage: python3 bin/m3_window.py [--cut 2026-11-15] [--json]
นิยาม rework (ตรงกับ order_log.py): attempts > 0
"""
import argparse, json, os, pathlib

BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))
LE = BASE / "growth" / "ledger.jsonl"


def rows():
    if not LE.exists():
        return []
    return [json.loads(l) for l in LE.read_text(encoding="utf-8").splitlines() if l.strip()]


def m3(sub):
    if not sub:
        return None, 0
    rw = sum(1 for r in sub if (r.get("attempts") or 0) > 0)
    return rw / len(sub) * 100, len(sub)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cut", default="2026-11-15")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--exclude", default="audit|ab5|seat-value|critic-run|trace-eval|engine-fire|order-gate|meta-", help="regex ของ slug ที่เป็นงานวัดผล ไม่ใช่งานจริง")
    a = ap.parse_args()

    import re as _re
    rs_all = rows()
    ex = _re.compile(a.exclude, _re.I)
    rs = [r for r in rs_all if not ex.search(r.get("slug", ""))]
    skipped = len(rs_all) - len(rs)
    cut = a.cut.replace("-", "")
    before = [r for r in rs if str(r.get("ts", ""))[:10].replace("-", "") < cut]
    after = [r for r in rs if str(r.get("ts", ""))[:10].replace("-", "") >= cut]
    b, bn = m3(before)
    f, fn = m3(after)

    out = {"cutoff": a.cut, "meta_rows_excluded": skipped, "before": {"m3": None if b is None else round(b, 1), "n": bn},
           "after": {"m3": None if f is None else round(f, 1), "n": fn}}
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0
    print(f"(ตัดแถวงานวัดผลออก {skipped} แถว)")

    def line(tag, m, n):
        return f"{tag}: {n} งาน · M3 {'n/a' if m is None else f'{m:.0f}%'}"

    print(line("ก่อน cutoff", b, bn))
    print(line("หลัง cutoff", f, fn))
    if b is not None and f is not None:
        print(f"เปลี่ยน: {f - b:+.0f} จุด (ลบ = ดีขึ้น)")
    seats = {}
    for r in after:
        seats.setdefault(r.get("seat", "?"), []).append(r)
    if seats:
        print("หลัง cutoff แยกที่นั่ง:")
        for s, v in sorted(seats.items()):
            m, n = m3(v)
            print(f"  {s}: {n} งาน · rework {m:.0f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
