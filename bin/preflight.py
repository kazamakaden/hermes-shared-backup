#!/usr/bin/env python3
"""preflight.py — ประตูก่อนส่งงาน ครบในคำสั่งเดียว
usage: python3 bin/preflight.py <order.md> [--artifact FILE --nums-file FILE]
ลำดับ: 1) dispatch_gate (header + score ≥70)  2) seat_gate (>1 ที่นั่งต้องมี WHY)
        3) ถ้ามี artifact: critic_run (gate.check_output)
exit 0 = ส่งได้ · 1 = ห้ามส่ง
"""
import argparse, pathlib, subprocess, sys

BIN = pathlib.Path(__file__).resolve().parent


def run(script, args):
    p = subprocess.run([sys.executable, str(BIN / script)] + args, capture_output=True, text=True)
    tail = (p.stdout or p.stderr).strip().splitlines()
    return p.returncode, tail[-2:] if tail else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("order")
    ap.add_argument("--artifact", default="")
    ap.add_argument("--nums-file", default="")
    ap.add_argument("--nums", default="")
    a = ap.parse_args()

    checks = []
    rc1, out1 = run("dispatch_gate.py", [a.order, "--quiet"])
    checks.append(("dispatch_gate (header+score>=70)", rc1, out1))
    rc2, out2 = run("seat_gate.py", [a.order])
    checks.append(("seat_gate (1 ที่นั่งค่าเริ่มต้น)", rc2, out2))

    if a.artifact:
        args = ["--file", a.artifact] if False else [a.artifact]
        if a.nums_file:
            args += ["--nums-file", a.nums_file]
        elif a.nums:
            args += ["--nums", a.nums]
        rc3, out3 = run("critic_run.py", args)
        checks.append(("critic_run (gate.check_output)", rc3, out3))

    ok = all(c[1] == 0 for c in checks)
    for name, rc, out in checks:
        print(f"{'PASS' if rc == 0 else 'FAIL'} · {name}")
        for line in out:
            print("   ", line)
    print("SEND OK" if ok else "HOLD — ห้ามส่งจนกว่าจะผ่านทุกข้อ")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
