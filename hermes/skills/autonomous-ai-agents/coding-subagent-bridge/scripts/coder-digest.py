#!/usr/bin/env python3
"""Daily digest of delegated coding jobs for the coding-subagent-bridge skill.

Reads coder-logs/*.summary.json (written by hermes-coder) and prints a short
report: volume, spend, failures, and runs nobody has verified yet.

  python3 coder-digest.py                      # last 24h + 7d rollup
  python3 coder-digest.py --hours 48
  python3 coder-digest.py --mark-verified <label> --note "pytest 12 passed, gate OK"

Deploy to /shared/bin/coder-digest.py (host: /root/hermes_shared/bin/).
"""
import argparse
import glob
import json
import os
import time

LOGDIR = next(
    (p for p in ("/shared/coder-logs", "/root/hermes_shared/coder-logs") if os.path.isdir(p)),
    "/shared/coder-logs",
)


def load():
    runs = []
    for path in glob.glob(os.path.join(LOGDIR, "*.summary.json")):
        try:
            d = json.load(open(path))
        except Exception:
            continue
        d["_path"] = path
        d["_mtime"] = os.path.getmtime(path)
        vpath = path.replace(".summary.json", ".verified.json")
        d["_verified"] = json.load(open(vpath)) if os.path.exists(vpath) else None
        runs.append(d)
    return sorted(runs, key=lambda r: r["_mtime"], reverse=True)


def money(runs):
    return sum(r.get("spend_usd") or 0 for r in runs), sum(r.get("spend_cny") or 0 for r in runs)


def line(r):
    flag = "OK " if r.get("ok") else "FAIL"
    ver = "verified" if r["_verified"] else "UNVERIFIED"
    mins = (r.get("duration_sec") or 0) / 60
    return (
        f"- {time.strftime('%m-%d %H:%M', time.gmtime(r['_mtime']))} UTC [{flag}] "
        f"{r.get('label')} ({r.get('engine')}, {mins:.1f}m, ${(r.get('spend_usd') or 0):.4f}) "
        f"{ver} :: {r.get('dir')}"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=int, default=24)
    ap.add_argument("--mark-verified")
    ap.add_argument("--note", default="")
    args = ap.parse_args()

    runs = load()

    if args.mark_verified:
        target = next((r for r in runs if r.get("label") == args.mark_verified), None)
        if not target:
            print(f"no run labelled {args.mark_verified!r} in {LOGDIR}")
            return 1
        out = target["_path"].replace(".summary.json", ".verified.json")
        json.dump(
            {
                "label": args.mark_verified,
                "note": args.note,
                "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            },
            open(out, "w"),
            indent=2,
        )
        print(f"marked verified: {out}")
        return 0

    now = time.time()
    day = [r for r in runs if now - r["_mtime"] <= args.hours * 3600]
    week = [r for r in runs if now - r["_mtime"] <= 7 * 86400]

    if not runs:
        print("Coder digest: ยังไม่มีงานที่ delegate เลย (ไม่มีไฟล์ใน coder-logs)")
        return 0

    usd_d, cny_d = money(day)
    usd_w, cny_w = money(week)
    fails = [r for r in day if not r.get("ok")]
    unverified = [r for r in day if r.get("ok") and not r["_verified"]]

    print(f"Coder digest — {len(day)} งานใน {args.hours} ชม.ล่าสุด")
    print(f"Spend: ${usd_d:.4f} USD + ¥{cny_d:.2f} CNY (7 วัน: ${usd_w:.4f} + ¥{cny_w:.2f})")
    print(f"ผล: {len(day) - len(fails)} สำเร็จ / {len(fails)} ล้มเหลว | ยังไม่ตรวจซ้ำ: {len(unverified)}")

    if fails:
        print("\nล้มเหลว (ต้องดู log ก่อนตัดสินใจ):")
        for r in fails:
            print(line(r))
    if unverified:
        print("\nok=true แต่ยังไม่มีใครรันเทสต์ซ้ำ (ห้ามเชื่อคำรายงาน):")
        for r in unverified:
            print(line(r))
    if day and not fails and not unverified:
        print("\nทุกงานในรอบนี้ผ่านและตรวจซ้ำแล้ว")
    print("\n7 วันล่าสุด:")
    for r in week[:10]:
        print(line(r))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
