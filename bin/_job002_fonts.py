#!/usr/bin/env python3
"""job002 fonts: download Noto Sans Thai woff2 (400/500/700) into site/Font/"""
import pathlib, re, subprocess

DST = pathlib.Path("/root/hermes_shared/out/agy/jobs/002-ka-resume/site/Font")
DST.mkdir(parents=True, exist_ok=True)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
URL = "https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@400;500;600;700&display=swap"
css = subprocess.run(["curl", "-sS", "-m", "40", "-A", UA, URL], capture_output=True, text=True).stdout
print("css bytes", len(css))
# parse blocks
blocks = re.findall(r"@font-face\s*{(.*?)}", css, re.S)
urls = {}
for b in blocks:
    m = re.search(r"src:\s*url\((https://[^)]+)\)", b)
    w = re.search(r"font-weight:\s*(\d+)", b)
    r = re.search(r"unicode-range:\s*([^;]+);", b)
    if m and w:
        urls.setdefault(int(w.group(1)), []).append((m.group(1), r.group(1) if r else ""))
print({k: len(v) for k, v in urls.items()})
# take the thai subset blocks (unicode-range containing 0E01) and latin blocks
out = []
for wt, lst in sorted(urls.items()):
    for i, (u, ur) in enumerate(lst):
        if "0E01" in ur or "latin" not in ur:
            # download
            fn = f"NotoSansThai-{wt}-{i}.woff2"
            p = DST / fn
            subprocess.run(["curl", "-sS", "-m", "40", "-o", str(p), u])
            print(wt, i, p.stat().st_size if p.exists() else 0, ur[:60])
            out.append((wt, fn, ur))
print("total downloaded", len(out))
