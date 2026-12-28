#!/usr/bin/env python3
"""remove duplicate Noto woff2 (weights 500/600/700 identical to 400 variable) from clone Font dir"""
import pathlib
d = pathlib.Path("/root/hermes_shared/out/ka_resume_src/Font")
removed = []
for f in sorted(d.glob("NotoSansThai-*")):
    if not f.name.startswith("NotoSansThai-400-"):
        f.unlink()
        removed.append(f.name)
print("removed:", removed)
print("left:", sorted(p.name for p in d.glob("NotoSansThai-*")))
