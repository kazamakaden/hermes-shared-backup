#!/usr/bin/env python3
import glob, importlib.util, os, shutil, sys
print("which:", shutil.which("yt-dlp"), shutil.which("yt-dlp_linux"))
for pat in ["/root/.local/bin/yt*", "/usr/local/bin/yt*", "/root/*/bin/yt*", "/opt/**/yt-dlp*"]:
    for p in glob.glob(pat, recursive=True)[:10]:
        print("found:", p)
for m in ["youtube_transcript_api", "yt_dlp"]:
    print(m, "->", bool(importlib.util.find_spec(m)))
print("py:", sys.executable)
