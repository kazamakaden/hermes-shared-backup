#!/usr/bin/env python3
"""Fetch Thai/English subtitles for a YouTube video into /root/hermes_shared/tmp/<id>.th.vtt (stripped)."""
import json, re, subprocess, sys, pathlib, urllib.request

vid = sys.argv[1]
outdir = pathlib.Path("/root/hermes_shared/tmp")
outdir.mkdir(parents=True, exist_ok=True)

# metadata via oembed (cheap)
try:
    meta = json.load(urllib.request.urlopen(
        f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json", timeout=20))
    print("title:", meta.get("title"), "| channel:", meta.get("author_name"))
except Exception as e:  # noqa: BLE001
    print("oembed err", e)

cmd = ["yt-dlp", "--extractor-args", "youtube:player_client=android_vr", "--skip-download",
       "--write-auto-subs", "--sub-langs", "th.*,en.*", "--sub-format", "vtt",
       "-o", str(outdir / "%(id)s.%(ext)s"), f"https://www.youtube.com/watch?v={vid}"]
p = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
print("yt-dlp rc", p.returncode, (p.stderr or "")[-300:])
vtts = sorted(outdir.glob(f"{vid}*.vtt"))
print("vtt:", [v.name for v in vtts])

def parse(vtt_path):
    cues = []
    ts = None
    for line in vtt_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if "-->" in line:
            ts = line.split("-->")[0].strip()[:8]
            continue
        if line.strip() and not line.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")) and ts:
            txt = re.sub(r"<[^>]+>", "", line).strip()
            if txt:
                cues.append((ts, txt))
                ts = None
    # stitch rolling captions
    prev, final = [], []
    for t, txt in cues:
        toks = txt.split()
        ov = 0
        for k in range(min(len(prev), len(toks)), 0, -1):
            if prev[-k:] == toks[:k]:
                ov = k
                break
        new = toks[ov:]
        if new:
            final.append((t, " ".join(new)))
        prev = toks
    return final

if vtts:
    pick = next((v for v in vtts if ".th" in v.name), vtts[0])
    lines = parse(pick)
    out = outdir / f"{vid}.txt"
    out.write_text("\n".join(f"[{t}] {x}" for t, x in lines), encoding="utf-8")
    print("wrote", out, "lines", len(lines), "chars", sum(len(x) for _, x in lines), "from", pick.name)
