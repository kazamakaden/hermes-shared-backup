#!/usr/bin/env python3
"""clean_trash.py — ล้างขยะที่ปลอดภัยบน host (apt cache, pip cache, /tmp ขยะ, journal)
ใช้: python3 /root/hermes_shared/bin/clean_trash.py [--dry]
"""
import argparse, pathlib, shutil, subprocess

DIR_TARGETS = [
    "/var/cache/apt/archives",
    "/root/.cache/pip",
    "/root/.cache/node-gyp",
    "/root/.cache/pnpm",
    "/root/.cache/uv",
    "/tmp/uvcache",
    "/tmp/statepush",
]
FILE_TARGETS = [
    "/tmp/chrome.deb",
]


def path_mb(p: pathlib.Path):
    if not p.exists():
        return 0.0
    if p.is_file():
        return p.stat().st_size / 2**20
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / 2**20


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    before = shutil.disk_usage("/").free / 2**30
    total = 0.0
    for t in DIR_TARGETS:
        p = pathlib.Path(t)
        mb = path_mb(p)
        if mb < 0.1:
            continue
        total += mb
        if not a.dry:
            shutil.rmtree(p, ignore_errors=True)
        print(f"{'will clean' if a.dry else 'cleaned'} {t}: {mb:.0f} MB")
    for t in FILE_TARGETS:
        p = pathlib.Path(t)
        mb = path_mb(p)
        if mb < 0.1:
            continue
        total += mb
        if not a.dry:
            p.unlink(missing_ok=True)
        print(f"{'will clean' if a.dry else 'cleaned'} {t}: {mb:.0f} MB")

    if not a.dry:
        r = subprocess.run(["journalctl", "--vacuum-size=100M"], capture_output=True, text=True, timeout=120)
        print("journal:", (r.stdout or r.stderr).strip().splitlines()[-1] if (r.stdout or r.stderr).strip() else "ok")

    after = shutil.disk_usage("/").free / 2**30
    print(f"total {total:.0f} MB · free {before:.1f}G -> {after:.1f}G")


if __name__ == "__main__":
    main()
