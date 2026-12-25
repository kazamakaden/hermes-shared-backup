#!/usr/bin/env python3
"""ชันสูตร manifest drift: mtime + hash เทียบไฟล์จริง + baseline"""
import hashlib, json, os, pathlib, time

def st(p):
    try:
        s = os.stat(p)
        return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(s.st_mtime)), s.st_size
    except OSError:
        return "missing", 0

def sha(p):
    try:
        return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
    except OSError:
        return "missing"

MANI = "/usr/local/sbin/host_exec.manifest"
BASE = "/root/hermes_shared/.integrity_baseline.json"
AK = "/root/.ssh/authorized_keys"
EX = "/usr/local/sbin/host_exec.py"

for p in (MANI, EX, AK, BASE):
    print("stat", p, st(p))

cur = {"authorized_keys": sha(AK), "host_exec": sha(EX), "manifest": sha(MANI)}
print("baseline:", pathlib.Path(BASE).read_text())
print("current :", json.dumps(cur))

try:
    d = json.loads(pathlib.Path(MANI).read_text())
except Exception as e:
    print("manifest unreadable:", e)
    raise SystemExit(0)

print("manifest entries:", len(d))
for k, v in d.items():
    # locate actual file: search shared bin & sbin
    cands = [f"/root/hermes_shared/bin/{k}", f"/usr/local/sbin/{k}", k if k.startswith("/") else ""]
    real = None
    for c in cands:
        if c and os.path.isfile(c):
            real = c
            break
    if real is None:
        print(f"  {k}: manifest={v[:12]} file=NOT FOUND")
        continue
    h = sha(real)
    ctime, sz = st(real)
    print(f"  {k}: manifest={v[:12]} file={h[:12]} {'MATCH' if h == v else 'MISMATCH'} mtime={ctime} size={sz}")
