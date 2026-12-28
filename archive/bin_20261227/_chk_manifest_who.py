#!/usr/bin/env python3
"""หาใครเขียน manifest ตอน 08:12 UTC: ดู crontab, ไฟล์ host ที่เปลี่ยนช่วงนั้น, log hermes"""
import os, subprocess, time, pathlib

def run(c):
    try:
        return subprocess.run(c, shell=True, capture_output=True, text=True, timeout=20).stdout
    except Exception as e:
        return f"ERR {e}"

print("== crontab ==")
print(run("crontab -l 2>/dev/null"))

lo = time.mktime(time.strptime("2026-12-25 07:50:00", "%Y-%m-%d %H:%M:%S"))
hi = time.mktime(time.strptime("2026-12-25 08:25:00", "%Y-%m-%d %H:%M:%S"))
print("== files touched 07:50-08:25 UTC (limited) ==")
hits = []
for root in ("/root", "/usr/local/sbin", "/var/log", "/tmp"):
    for dp, dn, fn in os.walk(root):
        if "/.git" in dp or "/node_modules" in dp or "nlm-chrome" in dp or "cache" in dp.lower():
            continue
        for f in fn:
            p = os.path.join(dp, f)
            try:
                st = os.lstat(p)
            except OSError:
                continue
            if lo <= st.st_mtime <= hi:
                hits.append((st.st_mtime, p, st.st_size))
hits.sort()
for t, p, s in hits[:80]:
    print(time.strftime("%H:%M:%S", time.localtime(t)), p, s)
print("... total", len(hits))
