#!/usr/bin/env python3
"""quarantine.py — แทนการลบไฟล์ในโฟลเดอร์ Syncthing: ย้ายไป /root/hermes_shared/quarantine แทน
usage: quarantine.py PATH [PATH ...]   (ค่อยลบจริงทีหลังเมื่อมั่นใจ)"""
import os, pathlib, shutil, sys, time
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
Q = SH / "quarantine"


def main():
    if len(sys.argv) < 2:
        print(__doc__); return 1
    Q.mkdir(parents=True, exist_ok=True)
    for a in sys.argv[1:]:
        p = pathlib.Path(a)
        if not p.exists():
            print("missing:", a); continue
        dst = Q / (time.strftime("%Y%m%d-%H%M%S") + "_" + p.name)
        shutil.move(str(p), str(dst))
        print(f"quarantined {p} -> {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
