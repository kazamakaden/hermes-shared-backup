#!/usr/bin/env python3
"""gate_text.py — reject degenerate model output before it is chained or shipped.
usage: python3 gate_text.py <file|-> [--min 80]
exit 0 = usable · 1 = garbled/too short (do not pass downstream, do not ship)

Catches the shapes a free/router tier produces when it collapses: foreign-script
glyphs inside Thai, repeated n-grams, replacement characters, empty-ish replies.
"""
import argparse
import pathlib
import re
import sys

FOREIGN = r"[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af\u0400-\u04ff\u0600-\u06ff]"


def problems(text, min_len=80):
    out = []
    body = text.strip()
    if len(body) < min_len:
        out.append(f"too short ({len(body)} < {min_len})")
    glyphs = len(re.findall(FOREIGN, text))
    if glyphs > 10:
        out.append(f"{glyphs} foreign-script glyphs")
    if re.search(r"(.{2,4})\1{3,}", text):
        out.append("repetition collapse")
    bad = len(re.findall(r"[\ufffd\x00-\x08\x0b\x0c\x0e-\x1f]", text))
    if bad:
        out.append(f"{bad} replacement/control chars")
    letters = len(re.findall(r"[A-Za-z\u0e00-\u0e7f]", text))
    if text and letters < len(text) * 0.25:
        out.append(f"letter share {letters}/{len(text)} too low")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--min", type=int, default=80)
    a = ap.parse_args()
    if a.file == "-":
        text = sys.stdin.read()
    else:
        p = pathlib.Path(a.file)
        if not p.is_file():
            print(f"FAIL: not found {p}")
            return 2
        text = p.read_text(encoding="utf-8", errors="replace")
    r = problems(text, a.min)
    print(("FAIL: " + " · ".join(r)) if r else "PASS: text looks sane")
    return 1 if r else 0


if __name__ == "__main__":
    sys.exit(main())
