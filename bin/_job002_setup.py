#!/usr/bin/env python3
"""prepare job 002-ka-resume: copy repo into agy job workdir + index landing"""
import pathlib, shutil
SRC = pathlib.Path("/root/hermes_shared/out/ka_resume_src")
DST = pathlib.Path("/root/hermes_shared/out/agy/jobs/002-ka-resume/site")
if DST.exists():
    print("exists", DST)
else:
    DST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SRC, DST, ignore=shutil.ignore_patterns(".git"))
    print("copied ->", DST)
for p in sorted(DST.iterdir()):
    print(" ", p.name)
