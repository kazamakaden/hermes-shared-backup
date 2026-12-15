#!/usr/bin/env python3
"""Validate a Hermes/Agent skill folder. Usage: validate.py <skill-dir>"""
import os, re, sys

MAX_DESC = 60
MAX_BODY_LINES = 500
REQUIRED = ("name", "description")

def parse_front(text):
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end == -1:
        return None, text
    block = text[3:end]
    body = text[end + 4:]
    meta = {}
    for line in block.splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            meta[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return meta, body

def main(path):
    errors, warns = [], []
    skill = os.path.join(path, "SKILL.md")
    if not os.path.isfile(skill):
        print(f"ERROR missing {skill}"); return 1
    text = open(skill, encoding="utf-8").read()
    meta, body = parse_front(text)
    if meta is None:
        print("ERROR: missing or malformed YAML frontmatter (--- ... ---)"); return 1
    for k in REQUIRED:
        if not meta.get(k):
            errors.append(f"missing frontmatter field: {k}")
    name = meta.get("name", "")
    if name and name != os.path.basename(os.path.abspath(path)):
        errors.append(f"name '{name}' != directory '{os.path.basename(os.path.abspath(path))}'")
    desc = meta.get("description", "")
    if len(desc) > MAX_DESC:
        errors.append(f"description is {len(desc)} chars (max {MAX_DESC})")
    if desc.lower().strip() == os.path.basename(os.path.dirname(os.path.abspath(path))).lower():
        errors.append("description is just the category name")
    lines = body.count("\n") + 1
    if lines > MAX_BODY_LINES:
        warns.append(f"body is {lines} lines (target < {MAX_BODY_LINES})")
    if "\t" in body:
        warns.append("body contains tab characters")
    for m in re.finditer(r"(?:references|scripts|templates|assets)/[\w./-]+\.\w+", text):
        rel = m.group(0).rstrip(".,`)")
        if not os.path.exists(os.path.join(path, rel)):
            errors.append(f"referenced file does not exist: {rel}")
    for m in re.finditer(r"(?<![\w./])(/(?:root|home|Users|tmp)/[\w./-]+)", text):
        warns.append(f"absolute path in skill: {m.group(1)}")
    for w in warns:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    print(f"\n{name or '?'}: {len(desc)}-char description, {lines}-line body, "
          f"{'FAIL' if errors else 'OK'}")
    return 1 if errors else 0

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1]))
