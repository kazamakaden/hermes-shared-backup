#!/usr/bin/env python3
"""dedupe VTT ของวิดีโอ YT แล้วเขียน th.txt (host)"""
import pathlib, subprocess, sys

vid = sys.argv[1]
d = pathlib.Path(f"/root/hermes_shared/tmp/yt_{vid}")
vtt = next(d.glob("*.th*.vtt"))
script = "/root/.hermes/skills/media/youtube-content/scripts/vtt_dedupe.py"
r = subprocess.run(["python3", script, str(vtt)], capture_output=True, text=True, timeout=120)
out = r.stdout
(d / "th.txt").write_text(out, encoding="utf-8")
print("stderr:", r.stderr.strip()[:300])
print("lines:", len(out.splitlines()), "chars:", len(out))
print("--- head ---")
print("\n".join(out.splitlines()[:8]))
print("--- tail ---")
print("\n".join(out.splitlines()[-8:]))
