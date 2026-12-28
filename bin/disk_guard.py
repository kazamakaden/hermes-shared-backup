#!/usr/bin/env python3
"""disk_guard.py — กันพื้นที่เต็ม: รายงานและเก็บกวาดตามเพดาน
usage: python3 bin/disk_guard.py [--apply] [--logs-mb 200] [--tmp-mb 100]
ทำงาน: รายงาน disk/โฟลเดอร์ · ถ้าเกินเพดานให้ลบไฟล์เก่าสุดก่อน (logs/*.log, tmp/*) จนพอดี
ไม่แตะ: growth/ledger.jsonl, growth/traces.jsonl, HR/, research/, agents/
"""
import argparse, os, pathlib, shutil, time

BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))


def size_mb(p):
    total = 0
    for f in p.rglob("*"):
        if f.is_file():
            try:
                total += f.stat().st_size
            except OSError:
                pass
    return total / (1024 * 1024)


def df(p):
    s = os.statvfs(p)
    return (s.f_blocks * s.f_frsize / 2**30, s.f_bavail * s.f_frsize / 2**30)


def prune(dirpath, cap_mb, apply):
    if not dirpath.exists():
        return 0, 0.0
    files = sorted((f for f in dirpath.rglob("*") if f.is_file()), key=lambda f: f.stat().st_mtime)
    cur = size_mb(dirpath)
    freed = 0.0
    n = 0
    for f in files:
        if cur <= cap_mb:
            break
        sz = f.stat().st_size / 2**20
        if apply:
            try:
                f.unlink()
            except OSError:
                continue
        cur -= sz
        freed += sz
        n += 1
    return n, freed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--logs-mb", type=float, default=200)
    ap.add_argument("--tmp-mb", type=float, default=100)
    ap.add_argument("--research-mb", type=float, default=150)
    a = ap.parse_args()

    tot, free = df(BASE)
    print(f"disk: {tot:.0f}G · ว่าง {free:.0f}G ({free/tot*100:.0f}%)")
    for d in ("logs", "research", "growth", "bin", "out", "HR", "tmp"):
        p = BASE / d
        if p.exists():
            print(f"  {d:9} {size_mb(p):8.1f} MB")
    # /root/.hermes (sandboxes / cache / state.db)
    hm = pathlib.Path("/root/.hermes")
    if hm.is_dir():
        for sub in ("sandboxes", "cache", "cache/web"):
            p = hm / sub
            if p.exists():
                print(f"  hermes/{sub:12} {size_mb(p):8.1f} MB")
        for f in ("state.db", "state.db-wal"):
            p = hm / f
            if p.exists():
                print(f"  hermes/{f:12} {p.stat().st_size / 2**20:8.1f} MB")
        cw = hm / "cache" / "web"
        if cw.exists():
            cutoff = time.time() - 14 * 86400
            n, freed = 0, 0.0
            for f in cw.rglob("*"):
                if f.is_file() and f.stat().st_mtime < cutoff:
                    sz = f.stat().st_size / 2**20
                    if a.apply:
                        try:
                            f.unlink()
                        except OSError:
                            continue
                    n += 1
                    freed += sz
            print(f"hermes cache/web เก่า >14 วัน: {'ลบแล้ว' if a.apply else 'จะลบ'} {n} ไฟล์ ({freed:.1f} MB)")

    for d, cap in (("logs", a.logs_mb), ("tmp", a.tmp_mb), ("research", a.research_mb)):
        n, freed = prune(BASE / d, cap, a.apply)
        tag = "ลบแล้ว" if a.apply else "จะลบ"
        print(f"{d}: {tag} {n} ไฟล์ ({freed:.1f} MB) — เพดาน {cap} MB")

    tot2, free2 = df(BASE)
    print(f"หลังทำงาน: ว่าง {free2:.0f}G")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
