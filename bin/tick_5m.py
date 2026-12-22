#!/usr/bin/env python3
"""tick_5m.py — runner เดียวสำหรับงานทุก 5 นาที (เรียงคิวกัน ไม่ให้ python ซ้อนกันบน 1 vCPU)
ลำดับ: slip_ocr -> tasks worker -> inbox_router"""
import pathlib, subprocess, sys

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
JOBS = [("slip_ocr.py", [], 240), ("tasks.py", ["worker"], 300), ("inbox_router.py", [], 180)]


def main():
    for name, args, to in JOBS:
        try:
            p = subprocess.run(["python3", str(SH / "bin" / name)] + args, capture_output=True, text=True, timeout=to)
            out = (p.stdout or p.stderr or "").strip().replace("\n", " | ")[:180]
            print(f"{name}: rc={p.returncode} {out}")
        except subprocess.TimeoutExpired:
            print(f"{name}: TIMEOUT ({to}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
