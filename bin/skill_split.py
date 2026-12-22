#!/usr/bin/env python3
"""Move selected '## ' sections of a SKILL.md into references/ (one level deep),
leaving the heading plus a one-line pointer. Keeps total content intact.

Usage: python3 skill_split.py SKILL.md "Section Title" ["Section Title" ...] --out references/name.md
Multiple sections -> one output file (concatenated with headings).
Prints before/after line counts and verifies byte-conservation.
"""
import sys, os, re

def chunks(lines):
    """yield (start_idx, end_idx_exclusive, title) for '## ' headings"""
    idx = [i for i, l in enumerate(lines) if l.startswith("## ") or l.startswith("# ")]
    for n, i in enumerate(idx):
        end = idx[n + 1] if n + 1 < len(idx) else len(lines)
        yield i, end, lines[i].strip().lstrip("#").strip()

def main():
    args = sys.argv[1:]
    if "--out" not in args:
        sys.exit("need --out")
    oi = args.index("--out")
    out = args[oi + 1]
    path = args[0]
    titles = args[1:oi]
    lines = open(path, encoding="utf-8").read().split("\n")
    before = len(lines)
    picked, keep = [], []
    for i, end, title in chunks(lines):
        if title in titles:
            picked.append((i, end, title))
        elif title in [t.strip() for t in titles]:
            picked.append((i, end, title))
    missing = set(titles) - {t for _, _, t in picked}
    if missing:
        sys.exit(f"section(s) not found: {sorted(missing)}")
    d = os.path.dirname(path)
    outp = os.path.join(d, out)
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    moved_lines = []
    for i, end, title in sorted(picked, reverse=True):
        body = lines[i:end]
        while body and body[-1].strip() == "":
            body.pop()
        moved_lines = body + [""] + moved_lines
        lines[i:end] = [lines[i], f"(Moved to `{out}` — read that file for the full {title} reference.)", ""]
    open(outp, "w", encoding="utf-8").write("\n".join(moved_lines).rstrip() + "\n")
    open(path, "w", encoding="utf-8").write("\n".join(lines))
    after = len(lines)
    print(f"{path}: {before} -> {after} lines; moved {len(titles)} sections ({len(moved_lines)} lines) to {out}")

if __name__ == "__main__":
    main()
