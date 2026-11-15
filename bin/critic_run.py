#!/usr/bin/env python3
"""critic_run.py — Critic ที่ "รันโค้ดตรวจ" ไม่ใช่ให้ความเห็น
usage:
  python3 bin/critic_run.py <file.md> [--nums-file path | --nums "1 2 3"] [--order]
checks: check_output (gate) · check_header + order_score (ถ้าเป็น ORDER)
verdict: PASS = ทุก check rc 0 ; FAIL = มีข้อใดล้ม (พิมพ์หลักฐานคำสั่ง+rc)
"""
import argparse, json, pathlib, subprocess, sys

BIN = pathlib.Path(__file__).resolve().parent


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    tail = (p.stdout or p.stderr).strip().splitlines()
    return {"cmd": " ".join(str(c) for c in cmd), "rc": p.returncode, "out": tail[-3:] if tail else []}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--nums-file")
    ap.add_argument("--nums", default="")
    ap.add_argument("--order", action="store_true")
    ap.add_argument("--no-gate", action="store_true", help="ข้าม gate.check_output (ใช้กับ ORDER ที่ไม่มีลิสต์ตัวเลข)")
    a = ap.parse_args()

    f = pathlib.Path(a.file)
    if not f.exists():
        print(json.dumps({"verdict": "FAIL", "why": f"missing {f}"}, ensure_ascii=False))
        return 2

    checks = []
    nums = a.nums
    if a.nums_file and pathlib.Path(a.nums_file).exists():
        nums = pathlib.Path(a.nums_file).read_text(encoding="utf-8").strip()
    if not a.no_gate:
        cmd = [sys.executable, str(BIN / "check_output.py"), "--file", str(f)]
        if nums:
            cmd += ["--nums", nums]
        checks.append({"name": "gate.check_output", **run(cmd)})

    if a.order:
        checks.append({"name": "order.check_header", **run([sys.executable, str(BIN / "check_header.py"), str(f)])})
        checks.append({"name": "order.score", **run([sys.executable, str(BIN / "order_score.py"), str(f)])})

    verdict = "PASS" if all(c["rc"] == 0 for c in checks) else "FAIL"
    print(json.dumps({"artifact": str(f), "verdict": verdict, "checks": checks}, ensure_ascii=False, indent=1))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
