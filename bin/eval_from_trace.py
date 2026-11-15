#!/usr/bin/env python3
"""eval_from_trace.py — eval ที่ "เกิดจาก trace" (ไม่เดา)
usage: python3 bin/eval_from_trace.py [--json]
อ่าน growth/traces.jsonl (+ growth/ledger.jsonl) แล้วสรุป:
  gate pass rate · ms ต่อ seat · chars ต่อ order · call ต่อ order · M3 rework
"""
import argparse, json, pathlib, statistics as st

import os
BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/growth").is_dir() or pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))
TR = BASE / "growth" / "traces.jsonl"
LE = BASE / "growth" / "ledger.jsonl"


def load(p):
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    tr, le = load(TR), load(LE)
    if not tr:
        print("ไม่มี trace — ใช้ bin/trace.py add ก่อน")
        return 1

    orders = {}
    for s in tr:
        o = orders.setdefault(s["order"], {"calls": 0, "chars": 0, "ms": 0, "gates": []})
        o["calls"] += 1
        o["chars"] += s.get("chars") or 0
        o["ms"] += s.get("ms") or 0
        if s.get("gate") not in (None, "-"):
            o["gates"].append(s["gate"])

    gates = [g for o in orders.values() for g in o["gates"]]
    pass_rate = (sum(1 for g in gates if g == "PASS") / len(gates) * 100) if gates else 0
    per_seat = {}
    for s in tr:
        per_seat.setdefault(s.get("seat", "-"), []).append(s.get("ms") or 0)

    m3 = None
    if le:
        rw = sum(1 for r in le if (r.get("attempts") or 0) > 0)
        m3 = rw / len(le) * 100

    out = {
        "spans": len(tr),
        "orders": len(orders),
        "gate_pass_rate": round(pass_rate, 1),
        "rework_M3": None if m3 is None else round(m3, 1),
        "chars_per_order": int(st.mean(o["chars"] for o in orders.values())),
        "calls_per_order": round(st.mean(o["calls"] for o in orders.values()), 1),
        "ms_by_seat": {k: int(st.mean(v)) for k, v in sorted(per_seat.items())},
    }
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    else:
        print(f"spans {out['spans']} · orders {out['orders']} · gate PASS {out['gate_pass_rate']}% · M3 {out['rework_M3']}%")
        print(f"chars/order {out['chars_per_order']} · calls/order {out['calls_per_order']}")
        for k, v in out["ms_by_seat"].items():
            print(f"  {k}: {v} ms/span")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
