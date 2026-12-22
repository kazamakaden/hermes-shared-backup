#!/usr/bin/env python3
"""Tidy split pointers in the 5 oversized skills:
 - shorten pointer wording
 - collapse runs of consecutive stubs that point at the same references file
"""
import re, pathlib

SK = pathlib.Path.home() / ".hermes/skills"
FILES = ["creative/p5js", "creative/claude-design", "autonomous-ai-agents/claude-code",
         "autonomous-ai-agents/coding-team"]

STUB = re.compile(r"^## (?P<title>.+)\n\(Moved to `(?P<ref>[^`]+)`[^\n]*\)\n?$")

def tidy(text):
    lines = text.splitlines()
    out, i = [], 0
    while i < len(lines):
        m = STUB.match("\n".join(lines[i:i + 2])) if i + 1 < len(lines) else None
        if not m:
            out.append(lines[i]); i += 1; continue
        ref, titles = m.group("ref"), [m.group("title")]
        i += 2
        while i + 1 < len(lines):
            m2 = STUB.match("\n".join(lines[i:i + 2]))
            if m2 and m2.group("ref") == ref:
                titles.append(m2.group("title")); i += 2
            else:
                break
        if len(titles) == 1:
            out.append(f"## {titles[0]}")
            out.append(f"Full details: `{ref}`.")
        else:
            out.append("## " + " · ".join(titles))
            out.append(f"Full details for these sections: `{ref}`.")
        out.append("")
    return "\n".join(out) + "\n"

for f in FILES:
    p = SK / f / "SKILL.md"
    t = p.read_text(encoding="utf-8")
    t2 = tidy(t)
    p.write_text(t2, encoding="utf-8")
    print(f, t.count("\n") + 1, "->", t2.count("\n") + 1)
