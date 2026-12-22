#!/usr/bin/env python3
"""Lint installed agent skills against agentskills.io rules.

Usage: python3 scripts/skill_lint.py [skill_root ...]
Default roots: ~/.hermes/skills and ~/.hermes/plugins/*/skills
Exit 1 if any ERROR found (ship gate: errors=0).
Checks: SKILL.md <= 500 lines, frontmatter name == folder name (lowercase/hyphens),
description present and <= 1024 chars, no nested references|scripts|assets/*/* files,
no README/CHANGELOG/INSTALLATION_GUIDE inside a skill dir.
"""
import os, re, sys, glob


def parse_fm(text):
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end < 0:
        return None, text
    fm = {}
    for line in text[3:end].splitlines():
        if ":" in line and not line.startswith((" ", "\t", "#")):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm, text[end + 4:]


def lint(root):
    rows = []
    for path in sorted(glob.glob(os.path.join(root, "**", "SKILL.md"), recursive=True)):
        if "/.archive/" in path:
            continue
        d = os.path.dirname(path)
        name = os.path.basename(d)
        text = open(path, encoding="utf-8", errors="ignore").read()
        lines = text.count("\n") + 1
        fm, _ = parse_fm(text)
        errs, warns = [], []
        if fm is None:
            errs.append("no-frontmatter")
            fm = {}
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", fm.get("name", "")):
            errs.append("bad-name")
        if fm.get("name") != name:
            warns.append("name!=dir")
        desc = fm.get("description", "")
        if not desc:
            errs.append("no-description")
        elif len(desc) > 1024:
            errs.append("desc>1024")
        if desc and not desc.startswith("Use when"):
            warns.append("desc-no-Use-when")
        if lines > 500:
            errs.append(f"lines={lines}>500")
        for sub in ("references", "scripts", "assets"):
            for f in glob.glob(os.path.join(d, sub, "*", "*")):
                if os.path.isfile(f):
                    warns.append("nested:" + os.path.relpath(f, d))
        for junk in ("README.md", "CHANGELOG.md", "INSTALLATION_GUIDE.md"):
            if os.path.exists(os.path.join(d, junk)):
                warns.append("junk:" + junk)
        rows.append((d.replace(root, "."), lines, errs, warns))
    return rows


def main():
    roots = sys.argv[1:] or [os.path.expanduser("~/.hermes/skills")] + sorted(
        glob.glob(os.path.expanduser("~/.hermes/plugins/*/skills")))
    nerr = nwarn = total = 0
    for root in roots:
        if not os.path.isdir(root):
            continue
        for rel, lines, errs, warns in lint(root):
            total += 1
            nerr += len(errs)
            nwarn += len(warns)
            if errs or warns:
                print(f"{rel} ({lines}L) ERR={errs} WARN={warns}")
    print(f"TOTAL skills={total} errors={nerr} warnings={nwarn}")
    sys.exit(1 if nerr else 0)


if __name__ == "__main__":
    main()
