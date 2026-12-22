#!/usr/bin/env python3
"""ตรวจ authorized_keys เทียบ baseline (read-only)"""
import hashlib, json, os, pathlib, time

AK = pathlib.Path("/root/.ssh/authorized_keys")
BASE = pathlib.Path("/root/hermes_shared/.integrity_baseline.json")
b = AK.read_bytes()
print("sha256 :", hashlib.sha256(b).hexdigest())
print("base   :", json.loads(BASE.read_text()).get("authorized_keys"))
st = AK.stat()
print("mtime  :", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)), "size", st.st_size)
print("lines  :")
for i, l in enumerate(b.decode(errors="replace").splitlines(), 1):
    parts = l.split()
    print(f"  {i}: opts={parts[0][:80] if l.startswith(('command=','from=','no-','restrict')) else '(none)'} type={parts[0] if not l.startswith(('command=','from=','no-','restrict')) else parts[1]} tail={l[-70:]}")
# ดูว่ามี key ไหนตรงกับ key ที่sandbox ใช้
sb = pathlib.Path("/root/ssh_keys_dummy")
print("ssh dir:", sorted(p.name for p in pathlib.Path("/root/.ssh").iterdir()))
