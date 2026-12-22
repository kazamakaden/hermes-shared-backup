#!/usr/bin/env python3
"""publish job002 rev3 -> /root/hermes_shared/out/ka_resume_src (git clone)"""
import pathlib, shutil
SRC = pathlib.Path("/root/hermes_shared/out/agy/jobs/002-ka-resume/site")
DST = pathlib.Path("/root/hermes_shared/out/ka_resume_src")
shutil.copyfile(SRC / "index.html", DST / "index.html")
n = 0
for f in sorted((SRC / "Font").glob("NotoSansThai-*.woff2")):
    shutil.copyfile(f, DST / "Font" / f.name)
    n += 1
print("copied index.html +", n, "woff2 files")
print("index size", (DST / "index.html").stat().st_size)
