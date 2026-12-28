#!/usr/bin/env python3
"""Tidy humanizer SKILL.md after split: collapse 7 pointer stubs into one, fix 'below' refs."""
import re, pathlib

p = pathlib.Path.home() / ".hermes/skills/creative/humanizer/SKILL.md"
t = p.read_text(encoding="utf-8")

# collapse the 7 stub headings into one pointer section
stub_re = re.compile(r"(## PERSONALITY AND SOUL\n\(Moved.*?\n)(?:\n## [^\n]+\n\(Moved to `references/patterns\.md`[^\n]*\n)+", re.S)
new_block = (
    "## The 34 pattern categories\n\n"
    "All pattern definitions live in `references/patterns.md` — read that file before step 1:\n"
    "PERSONALITY AND SOUL · CONTENT PATTERNS · LANGUAGE AND GRAMMAR PATTERNS · STYLE PATTERNS · "
    "COMMUNICATION PATTERNS · FILLER AND HEDGING · STYLE, RHYTHM, AND RHETORIC PATTERNS.\n"
)
t2, n = stub_re.subn(new_block, t)
print("collapsed stub blocks:", n)

t2 = t2.replace("Scan for the 34 patterns listed below.", "Scan for the 34 patterns in `references/patterns.md`.")
t2 = t2.replace("See PERSONALITY AND SOUL below.", "See PERSONALITY AND SOUL in `references/patterns.md`.")
t2 = t2.replace("(natural, varied, opinionated voice from the PERSONALITY AND SOUL section below)",
                "(natural, varied, opinionated voice from PERSONALITY AND SOUL in `references/patterns.md`)")
t2 = t2.replace("Identify all instances of the patterns above.", "Identify all instances of the 34 patterns in `references/patterns.md`.")
t2 = t2.replace("the telltale patterns below get baked in", "the telltale patterns in `references/patterns.md` get baked in")

p.write_text(t2, encoding="utf-8")
print("lines:", t2.count("\n") + 1)
for i, l in enumerate(t2.splitlines(), 1):
    if "below" in l.lower() and "pattern" in l.lower():
        print(i, l)
