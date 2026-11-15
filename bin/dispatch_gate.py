#!/usr/bin/env python3
"""dispatch_gate.py — ประตูก่อนส่ง ORDER ไปทำงาน (กัน rework ที่ต้นทาง)
usage: python3 bin/dispatch_gate.py <order.md> [--min 70]
เกณฑ์: check_header PASS + order_score >= min  → PASS (exit 0)
ไม่ผ่าน = ห้ามส่ง (exit 1) · บันทึกผลลง growth/dispatch.jsonl
"""
import argparse, json, os, pathlib, subprocess, sys

BIN = pathlib.Path(__file__).resolve().parent
BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, (p.stdout or p.stderr).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("order")
    ap.add_argument("--min", type=int, default=70)
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()

    f = pathlib.Path(a.order)
    if not f.exists():
        print(f"FAIL: not found {f}")
        return 2

    h_rc, h_out = run([sys.executable, str(BIN / "check_header.py"), str(f)])
    s_rc, s_out = run([sys.executable, str(BIN / "order_score.py"), str(f)])
    score = 0
    for line in s_out.splitlines():
        if "/100" in line:
            try:
                score = int(line.split("/100")[0].split(":")[-1].strip())
            except ValueError:
                score = 0
            break

    ok = h_rc == 0 and score >= a.min
    verdict = "PASS" if ok else "FAIL"
    row = {"order": f.name, "header": "PASS" if h_rc == 0 else "FAIL",
           "score": score, "min": a.min, "verdict": verdict}
    log = BASE / "growth" / "dispatch.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    if not a.quiet:
        if h_rc != 0:
            print(h_out)
        print(f"score {score}/100 (min {a.min})")
        print(verdict)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
