#!/usr/bin/env python3
"""seat_value.py — ที่นั่งไหน "คุ้ม" จากหลักฐานจริง (ledger + persona_ab logs)
usage: python3 bin/seat_value.py [--out growth/seat_value.md]
ไม่เรียก engine ไม่มีค่าใช้จ่าย: อ่าน growth/ledger.jsonl + logs/persona_ab*.md
"""
import argparse, json, pathlib, re, statistics

import os
BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/growth").is_dir() or pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))
LEDGER = BASE / "growth" / "ledger.jsonl"
LOGS = BASE / "logs"


def ratio(txt):
    """'6/6' -> 1.0 ; '10 levels' -> None"""
    m = re.fullmatch(r"\s*(\d+)\s*/\s*(\d+)\s*", str(txt))
    if not m:
        return None
    a, b = int(m.group(1)), int(m.group(2))
    return (a / b) if b else None


def ledger_rows():
    if not LEDGER.exists():
        return []
    return [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]


def seats(rows):
    out = {}
    for r in rows:
        s = out.setdefault(r.get("seat", "?"), {"n": 0, "rework": 0, "ratios": [], "engines": set()})
        s["n"] += 1
        s["rework"] += 1 if (r.get("attempts") or 0) > 0 else 0
        rt = ratio(r.get("tests"))
        if rt is not None:
            s["ratios"].append(rt)
        s["engines"].add(r.get("engine", "-"))
    return out


def ab_conditions():
    """อ่าน persona_ab logs: ชื่อ condition, เวลา, reply chars, จำนวนธง"""
    conds = []
    for f in sorted(LOGS.glob("persona_ab*.md")):
        txt = f.read_text(encoding="utf-8", errors="replace")
        name = None
        for line in txt.splitlines():
            if line.startswith("## "):
                name = line[3:].strip()
            m = re.search(r"\((\d+) chars · ([\d.]+)s", line)
            if m and name:
                conds.append({"file": f.name, "cond": name, "chars": int(m.group(1)), "sec": float(m.group(2)), "flags": None})
            f2 = re.search(r"ธงอัตโนมัติ:\s*(.+)", line)
            if f2 and conds:
                conds[-1]["flags"] = f2.group(1).strip()
    return conds


def flag_count(flags):
    if not flags:
        return None
    n = 0
    for part in flags.split("·"):
        part = part.strip()
        if "=" not in part:
            continue
        val = part.split("=", 1)[1].strip()
        if val.startswith("["):
            n += val.count("'") // 2
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="growth/seat_value.md")
    a = ap.parse_args()

    rows = ledger_rows()
    per_seat = seats(rows)
    lines = ["# SEAT VALUE — วัดจากงานจริง (ไม่เรียก engine)", "",
             f"ledger: {len(rows)} งาน · rework {sum(1 for r in rows if (r.get('attempts') or 0) > 0)} ครั้ง", "",
             "| ที่นั่ง | งาน | rework | rework% | tests เฉลี่ย | engine ที่ใช้ |", "|---|---|---|---|---|---|"]
    for name, s in sorted(per_seat.items(), key=lambda kv: -kv[1]["n"]):
        avg = f"{statistics.mean(s['ratios'])*100:.0f}%" if s["ratios"] else "n/a"
        lines.append(f"| {name} | {s['n']} | {s['rework']} | {s['rework']/s['n']*100:.0f}% | {avg} | {', '.join(sorted(s['engines']))} |")

    conds = ab_conditions()
    if conds:
        lines += ["", "## A/B จริง (logs/persona_ab*)", "", "| condition | chars | วินาที | ธง (ตัวเลข+คำเปรียบเทียบ) |", "|---|---|---|---|"]
        for c in conds:
            lines.append(f"| {c['cond']} | {c['chars']} | {c['sec']} | {flag_count(c['flags'])} |")
        single = [c["sec"] for c in conds if "เดี่ยว" in c["cond"]]
        chain = [c["sec"] for c in conds if c["cond"].startswith("ข-")]
        if single and chain:
            lines += ["", f"single เฉลี่ย {statistics.mean(single):.1f}s · chain {sum(chain):.1f}s "
                          f"({sum(chain)/statistics.mean(single):.1f} เท่า) จาก call {len(chain)} ครั้ง"]
    out = BASE / a.out
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
