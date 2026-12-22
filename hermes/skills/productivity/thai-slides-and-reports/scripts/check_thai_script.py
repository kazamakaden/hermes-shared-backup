#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scan Thai deliverable sources for stray non-Thai script glyphs and estimate spoken time.

Usage:
    python3 check_thai_script.py build.py [more files...]

Exits 1 when a foreign-script token is found (Korean, CJK, Japanese kana, Arabic, Hebrew, Khmer,
Cyrillic appear when a Thai word gets replaced/mangled during drafting and render without tofu).
Also prints the Thai character count and the seconds it needs at 8 chars/second.
"""
import re
import sys

FOREIGN = re.compile(
    r"[\uac00-\ud7af\u1100-\u11ff\u3040-\u30ff\u4e00-\u9fff\u0600-\u06ff\u0750-\u077f\u0590-\u05ff"
    r"\u1780-\u17ff\u0400-\u04ff]"
)
THAI = re.compile(r"[\u0e00-\u0e7f]")


def main(paths):
    bad = 0
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        for i, line in enumerate(lines, 1):
            for m in FOREIGN.finditer(line):
                s = max(0, m.start() - 12)
                e = min(len(line), m.end() + 12)
                print(f"{path}:{i}: foreign glyph {m.group(0)!r} in …{line[s:e]}…")
                bad += 1
        thai_chars = sum(len(THAI.findall(line)) for line in lines)
        nonspace = len(re.sub(r"\s", "", "".join(lines)))
        print(f"[{path}] thai_chars={thai_chars} -> ~{thai_chars / 8:.0f}s spoken at 8 ch/s")
        print(f"[{path}] nonspace_chars={nonspace} -> ~{nonspace / 480:.1f} min read-aloud at 8 ch/s")
    if bad:
        print(f"FAIL: {bad} foreign-script hit(s) — fix before rendering")
        return 1
    print("PASS: no foreign-script glyphs")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
