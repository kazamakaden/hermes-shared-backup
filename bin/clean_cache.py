#!/usr/bin/env python3
"""clean_cache.py — ล้าง cache ที่ปลอดภัยในคอนเทนเนอร์ (pip/hf/apt) แล้วรายงานพื้นที่
ใช้: python3 bin/clean_cache.py [--dry]
"""
import argparse, pathlib, shutil

TARGETS = ["/root/.cache/pip", "/root/.cache/huggingface", "/root/.cache/uv", "/var/cache/apt/archives"]


def dir_mb(p):
    if not p.exists():
        return 0.0
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / 2**20


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    before = shutil.disk_usage("/").free / 2**30
    total = 0.0
    for t in TARGETS:
        p = pathlib.Path(t)
        sz = dir_mb(p)
        if not sz:
            continue
        total += sz
        if not a.dry:
            shutil.rmtree(p, ignore_errors=True)
        print(f"{'จะล้าง' if a.dry else 'ล้าง'} {t}: {sz:.0f} MB")
    after = shutil.disk_usage("/").free / 2**30
    print(f"รวม: {total:.0f} MB · ว่างก่อน {before:.1f}G -> หลัง {after:.1f}G")


if __name__ == "__main__":
    main()
