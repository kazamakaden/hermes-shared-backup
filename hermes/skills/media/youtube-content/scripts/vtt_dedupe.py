#!/usr/bin/env python3
"""Collapse rolling YouTube auto-caption VTT into one readable timestamped text.

yt-dlp auto-subs repeat the tail of the previous cue as the head of the next one, so a
25-minute talk arrives as ~540 cues / ~95 KB where the real speech is ~16 KB. Reading the raw
file inflates a summary and double-counts every sentence.

Usage:
    python3 vtt_dedupe.py subs.th-orig.vtt            # one "[MM:SS] text" line per new fragment
    python3 vtt_dedupe.py subs.th-orig.vtt --plain    # single paragraph, no timestamps

A `cues= lines= chars_raw= chars_stitched=` summary goes to stderr. Expect roughly 1K chars per
minute of speech; a stitched total far above that means the stitch did not apply (a track that is
not rolling needs no dedupe) and you should read the input as-is.
"""
import re
import sys

SKIP = ("WEBVTT", "Kind:", "Language:", "NOTE", "STYLE", "REGION")


def parse(path):
    """Return [(start_timestamp, text)] for every cue in the VTT file."""
    raw = open(path, encoding="utf-8", errors="replace").read()
    cues = []
    for block in re.split(r"\n\s*\n", raw):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        ts = next((ln for ln in lines if "-->" in ln), None)
        if ts is None:
            continue
        text = " ".join(
            re.sub(r"<[^>]+>", "", ln).strip()
            for ln in lines
            if "-->" not in ln and not ln.startswith(SKIP)
        ).strip()
        if text:
            cues.append((ts.split("-->")[0].strip(), text))
    return cues


def mmss(ts):
    parts = ts.replace(",", ".").split(":")
    try:
        return f"{int(parts[0]) * 60 + int(parts[1]):02d}:{int(float(parts[2])):02d}"
    except (IndexError, ValueError):
        return "00:00"


def stitch(cues):
    """Drop each cue's prefix if it repeats the previous cue's tail."""
    prev, out = [], []
    for ts, txt in cues:
        toks = txt.split()
        overlap = 0
        for k in range(min(len(prev), len(toks)), 0, -1):
            if prev[-k:] == toks[:k]:
                overlap = k
                break
        if toks[overlap:]:
            out.append((mmss(ts), " ".join(toks[overlap:])))
        prev = toks
    return out


def main(argv):
    paths = [a for a in argv[1:] if not a.startswith("--")]
    if not paths:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    cues = parse(paths[0])
    lines = stitch(cues)
    body = " ".join(t for _, t in lines) if "--plain" in argv else "\n".join(f"[{ts}] {t}" for ts, t in lines)
    print(body)
    print(
        f"cues={len(cues)} lines={len(lines)} "
        f"chars_raw={sum(len(t) for _, t in cues)} chars_stitched={len(body)}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
