#!/usr/bin/env python3
"""clean_pass2.py — ล้าง cache/ของเก่าใน sandbox home ที่ไม่ได้ใช้แล้ว (มี --dry)
ลบเฉพาะ target/ ของ rust* (artifacts) และ cache .npm / pnpm store
"""
import argparse, pathlib, shutil

HOME = "/root/.hermes/sandboxes/docker/default/home"
DIR_TARGETS = [
    f"{HOME}/.npm",              # npm cache 573M (พ.ย.)
    f"{HOME}/rustbench/target",  # 564M build artifacts
    f"{HOME}/rustprod/target",   # 436M
    f"{HOME}/rustcheck/target",  # 211M
    "/root/.hermes/cache/pnpm/store",  # pnpm store cache 842M
]


def size_mb(p: pathlib.Path) -> float:
    if not p.exists():
        return 0.0
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / 2**20


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    before = shutil.disk_usage("/").free / 2**30
    total = 0.0
    for t in DIR_TARGETS:
        p = pathlib.Path(t)
        mb = size_mb(p)
        if mb < 0.1:
            continue
        total += mb
        if not a.dry:
            shutil.rmtree(p, ignore_errors=True)
        print(f"{'will clean' if a.dry else 'cleaned'} {t}: {mb:.0f} MB")
    after = shutil.disk_usage("/").free / 2**30
    print(f"total {total:.0f} MB · free {before:.1f}G -> {after:.1f}G")


if __name__ == "__main__":
    main()
