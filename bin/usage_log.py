#!/usr/bin/env python3
"""usage_log.py — บันทึกการใช้ token/ต้นทุน/ผล gate ต่อการเรียก 1 ครั้ง (ไว้วิเคราะห์สูตรคุ้มสุด)
usage: python3 bin/usage_log.py --kind code|research --engine groq --in 100 --out 900 --gate PASS [--note "..."]
"""
import argparse, datetime, json, pathlib, sys
SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
F = SH / "growth/usage.jsonl"
ap = argparse.ArgumentParser()
ap.add_argument("--kind", required=True); ap.add_argument("--engine", required=True)
ap.add_argument("--in", dest="tin", type=int, default=0); ap.add_argument("--out", dest="tout", type=int, default=0)
ap.add_argument("--gate", default="?"); ap.add_argument("--note", default="")
a = ap.parse_args()
price = {"deepseek": (0.15, 0.60), "deepseek-flash": (0.15, 0.60), "deepseek-v4-pro": (0.66, 1.98)}.get(a.engine, (0.0, 0.0))
cost = a.tin*price[0]/1e6 + a.tout*price[1]/1e6
rec = {"ts": datetime.datetime.now().isoformat(timespec="seconds"), "kind": a.kind, "engine": a.engine,
       "in": a.tin, "out": a.tout, "cost": round(cost, 6), "gate": a.gate, "note": a.note}
F.parent.mkdir(parents=True, exist_ok=True)
with F.open("a", encoding="utf-8") as fh: fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
print(f"logged: {rec['kind']} {rec['engine']} {a.tin}/{a.tout} tok ${cost:.5f} gate={a.gate}")
