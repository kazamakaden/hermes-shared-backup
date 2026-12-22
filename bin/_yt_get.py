#!/usr/bin/env python3
"""ดึง subs + metadata ของ YouTube ผ่าน host (android_vr) ไปไว้ /root/hermes_shared/tmp/yt_<id>/"""
import pathlib, subprocess, sys

VID = sys.argv[1]
OUT = pathlib.Path(f"/root/hermes_shared/tmp/yt_{VID}")
OUT.mkdir(parents=True, exist_ok=True)
print("yt-dlp:", subprocess.run(["yt-dlp", "--version"], capture_output=True, text=True).stdout.strip() or "MISSING")
meta = subprocess.run(["yt-dlp", "--skip-download", "--print",
                       "%(title)s|%(duration)s|%(upload_date)s|%(channel)s|%(view_count)s", VID],
                      capture_output=True, text=True, timeout=120)
print("meta:", meta.stdout.strip() or meta.stderr[-300:])
r = subprocess.run(["yt-dlp", "--extractor-args", "youtube:player_client=android_vr",
                    "--skip-download", "--write-auto-subs", "--write-subs",
                    "--sub-langs", "th.*,en.*", "--sub-format", "vtt",
                    "-o", str(OUT / "%(id)s.%(ext)s"), VID],
                   capture_output=True, text=True, timeout=300)
print("rc:", r.returncode)
print("stderr:", r.stderr[-500:])
for p in sorted(OUT.glob("*")):
    print(" ", p.name, p.stat().st_size)
