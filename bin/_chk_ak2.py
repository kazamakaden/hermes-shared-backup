#!/usr/bin/env python3
"""diff authorized_keys กับ backup/rollback หา lines ที่เพิ่ม-หาย"""
import pathlib, subprocess

cur = pathlib.Path("/root/.ssh/authorized_keys").read_text(errors="replace").splitlines()
for name in ["authorized_keys.rollback", "authorized_keys.bak-20261115-014729"]:
    p = pathlib.Path("/root/.ssh") / name
    if not p.exists():
        continue
    old = p.read_text(errors="replace").splitlines()
    print(f"== vs {name} (old {len(old)} lines, cur {len(cur)} lines)")
    for l in cur:
        if l not in old:
            print("  + ", l[-90:])
    for l in old:
        if l not in cur:
            print("  - ", l[-90:])
print("lsattr:", subprocess.run(["lsattr", "/root/.ssh/authorized_keys"], capture_output=True, text=True).stdout.strip())
print("keys in /root/.ssh/*.pub:")
for p in sorted(pathlib.Path("/root/.ssh").glob("*.pub")):
    print(" ", p.name, p.read_text().strip()[-60:])
