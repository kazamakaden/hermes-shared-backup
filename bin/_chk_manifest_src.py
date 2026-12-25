#!/usr/bin/env python3
"""หา session/ประวัติที่เขียน manifest วันนี้ 08:12 UTC"""
import os, re, time, pathlib

needle = re.compile(r"host_exec\.manifest")
lo = time.mktime(time.strptime("2026-12-25 07:00:00", "%Y-%m-%d %H:%M:%S"))
roots = ["/root/.hermes/sessions", "/root/.hermes/logs", "/root/.hermes/cron", "/root/.bash_history", "/root/.hermes/agent-hooks"]
for r in roots:
    if not os.path.exists(r):
        print("no", r)
        continue
    if os.path.isfile(r):
        files = [r]
    else:
        files = []
        for dp, dn, fn in os.walk(r):
            for f in fn:
                files.append(os.path.join(dp, f))
    for p in files:
        try:
            st = os.stat(p)
        except OSError:
            continue
        if st.st_mtime < lo - 3 * 3600:
            continue
        try:
            t = pathlib.Path(p).read_text(errors="ignore")
        except Exception:
            continue
        if needle.search(t):
            idx = [m.start() for m in needle.finditer(t)]
            print("HIT", p, time.strftime("%m-%d %H:%M:%S", time.localtime(st.st_mtime)), "n=", len(idx))
            for i in idx[:3]:
                print("   ...", t[max(0, i - 200):i + 250].replace("\n", " | ")[:450])

# dotfile check
for p in ("/root/.bash_history", "/root/.python_history"):
    if os.path.exists(p):
        st = os.stat(p)
        print("hist", p, time.strftime("%m-%d %H:%M:%S", time.localtime(st.st_mtime)), st.st_size)
        tail = pathlib.Path(p).read_text(errors="ignore").splitlines()[-40:]
        print("\n".join("   " + x for x in tail if "manifest" in x or "integrity" in x))
