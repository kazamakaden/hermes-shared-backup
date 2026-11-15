#!/usr/bin/env python3
"""trace.py — บันทึก span ของงานจริง (trace ก่อน แล้ว eval ทีหลัง)
usage:
  trace.py add --order SLUG --seat WORKER --engine groq --tool research.py --ms 41000 --chars 5993 --gate PASS [--note "..."]
  trace.py tail [-n 10]
เก็บ growth/traces.jsonl (1 บรรทัด = 1 step)
"""
import argparse, datetime, json, pathlib, sys

import os
BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))
JL = BASE / "growth" / "traces.jsonl"


def now():
    return (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y-%m-%d %H:%M:%S")


def cmd_add(a):
    JL.parent.mkdir(parents=True, exist_ok=True)
    row = {"ts": now(), "order": a.order, "seat": a.seat, "engine": a.engine, "tool": a.tool,
           "ms": a.ms, "chars": a.chars, "gate": a.gate, "note": a.note or ""}
    with JL.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("span:", json.dumps(row, ensure_ascii=False))


def cmd_tail(a):
    if not JL.exists():
        print("ยังไม่มี trace")
        return
    rows = [json.loads(l) for l in JL.read_text(encoding="utf-8").splitlines() if l.strip()]
    for r in rows[-a.n:]:
        print(f"{r['ts']} {r['order']:22} {r['seat']:10} {r['engine']:10} {r['ms']:>7}ms {r['chars']:>6}ch gate={r['gate']}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    add = sub.add_parser("add")
    add.add_argument("--order", required=True)
    add.add_argument("--seat", default="-")
    add.add_argument("--engine", default="-")
    add.add_argument("--tool", default="-")
    add.add_argument("--ms", type=int, default=0)
    add.add_argument("--chars", type=int, default=0)
    add.add_argument("--gate", default="-")
    add.add_argument("--note", default="")
    add.set_defaults(fn=cmd_add)
    tail = sub.add_parser("tail")
    tail.add_argument("-n", type=int, default=10)
    tail.set_defaults(fn=cmd_tail)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
