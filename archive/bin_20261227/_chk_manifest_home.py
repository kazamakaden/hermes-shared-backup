#!/usr/bin/env python3
"""ดูโครงสร้าง /root/.hermes + session ที่ active ช่วง 08:00-08:20 UTC วันนี้"""
import os, time, pathlib

H = "/root/.hermes"
print("== dirs ==")
for x in sorted(os.listdir(H)):
    p = os.path.join(H, x)
    st = os.stat(p)
    print(" ", x, "dir" if os.path.isdir(p) else "file", time.strftime("%m-%d %H:%M", time.localtime(st.st_mtime)))

for sub in ("sessions", "logs", "cron/output"):
    p = os.path.join(H, sub)
    if os.path.isdir(p):
        print(f"== {sub} newest ==")
        items = []
        for dp, dn, fn in os.walk(p):
            for f in fn:
                fp = os.path.join(dp, f)
                try:
                    items.append((os.stat(fp).st_mtime, fp))
                except OSError:
                    pass
        items.sort(reverse=True)
        for t, fp in items[:12]:
            print(" ", time.strftime("%m-%d %H:%M:%S", time.localtime(t)), fp)
