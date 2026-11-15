#!/usr/bin/env python3
"""order_log.py — บันทึกงานแต่ละ ORDER + นับ rework (metric M3) แบบอัตโนมัติ
usage:
  add    --slug checker-2 --seat WORKER --engine dsh --attempts 0 --tests 9/9 [--note "..."]
  report [--days 30]
เก็บที่ growth/ledger.jsonl + สรุป growth/ledger.md
"""
import argparse, json, pathlib, datetime, sys

import os as _os
BASE = pathlib.Path(_os.environ.get("TEAM_BASE_LOG") or ("/shared/growth" if pathlib.Path("/shared/growth").is_dir() else "/root/hermes_shared/growth"))
JL = BASE / "ledger.jsonl"
MD = BASE / "ledger.md"

def now():
    return (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y-%m-%d %H:%M")

def cmd_add(a):
    BASE.mkdir(parents=True, exist_ok=True)
    row = {"ts": now(), "slug": a.slug, "seat": a.seat, "engine": a.engine,
           "attempts": a.attempts, "tests": a.tests, "cost": a.cost, "note": a.note or ""}
    with JL.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("logged:", json.dumps(row, ensure_ascii=False))
    cmd_report(argparse.Namespace(days=30))

def load(days):
    if not JL.exists(): return []
    rows = [json.loads(l) for l in JL.read_text(encoding="utf-8").splitlines() if l.strip()]
    cut = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7) - datetime.timedelta(days=days)).strftime("%Y-%m-%d")
    return [r for r in rows if r["ts"][:10] >= cut]

def cmd_report(a):
    rows = load(a.days)
    if not rows:
        print("ยังไม่มีข้อมูล")
        return
    n = len(rows)
    rework = [r for r in rows if r.get("attempts", 0) > 0]
    m3 = len(rework) / n * 100
    total_attempts = sum(r.get("attempts", 0) for r in rows)
    cost = sum(float(r.get("cost") or 0) for r in rows)
    verdict = "PASS (≤10%)" if m3 <= 10 else ("WARN (10-25%)" if m3 <= 25 else "FAIL (>25%)")
    lines = [f"# LEDGER — งานที่ส่งมอบ ({a.days} วันล่าสุด)", "",
             f"อัปเดต: {now()} · งานทั้งหมด **{n}** · ต้องแก้งาน **{len(rework)}** · **M3 = {m3:.0f}% → {verdict}**",
             f"รวมรอบแก้: {total_attempts} · ค่าใช้จ่าย: ${cost:.4f}", "",
             "| เวลา | ORDER | ที่นั่ง | engine | รอบแก้ | เทสต์ | หมายเหตุ |", "|---|---|---|---|---|---|---|"]
    for r in rows[-40:]:
        lines.append(f"| {r['ts']} | {r['slug']} | {r['seat']} | {r.get('engine','-')} | {r.get('attempts',0)} | {r.get('tests','-')} | {r.get('note','')} |")
    MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nM3 (rework rate) = {m3:.0f}% → {verdict}")
    print(f"งาน {n} · ต้องแก้ {len(rework)} · ค่าใช้จ่าย ${cost:.4f}")
    print("เขียนสรุป:", MD)
    if a.days and len(rows) > 1:
        print("รายละเอียด:", ", ".join(f"{r['slug']}={r.get('attempts',0)}" for r in rows))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    ad = sub.add_parser("add")
    ad.add_argument("--slug", required=True); ad.add_argument("--seat", required=True)
    ad.add_argument("--engine", default="-"); ad.add_argument("--attempts", type=int, default=0)
    ad.add_argument("--tests", default="-"); ad.add_argument("--cost", type=float, default=0.0)
    ad.add_argument("--note", default="")
    ad.set_defaults(func=cmd_add)
    rp = sub.add_parser("report"); rp.add_argument("--days", type=int, default=30); rp.set_defaults(func=cmd_report)
    a = ap.parse_args(); a.func(a)
