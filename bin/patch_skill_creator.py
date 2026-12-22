#!/usr/bin/env python3
"""Append a 'Lint the library' section + checklist items to meta/skill-creator."""
import pathlib

p = pathlib.Path.home() / ".hermes/skills/meta/skill-creator/SKILL.md"
t = p.read_text(encoding="utf-8")

SECTION = """## Lint the library (after any skill edit)

Run the linter over every installed skill (local + plugin):

```bash
python3 /root/hermes_shared/bin/skill_lint.py
```

It checks the agentskills.io rules enforced here: `SKILL.md` <= 500 lines,
frontmatter `name` == folder name (lowercase/hyphens), `description` present
and <= 1024 chars, no nested `references/*/*` folders, no README/CHANGELOG
inside a skill dir. `errors=0` is the ship gate; `desc-no-Use-when` warnings are
advisory and inherited from Hermes' original catalog.

When a skill passes 500 lines, split it: `python3 /root/hermes_shared/bin/skill_split.py
<skill>/SKILL.md "Section Title" --out references/<topic>.md` moves a `## ` (or
`# `) section out and leaves a heading + pointer in place. Always back up first
(`tar czf /root/hermes_shared/backups/...`). Verify with the linter, never by eye.

"""

marker = "## Done Checklist"
assert marker in t
t = t.replace(marker, SECTION + marker, 1)
t = t.rstrip("\n") + "\n- [ ] `python3 /root/hermes_shared/bin/skill_lint.py` reports `errors=0`\n- [ ] SKILL.md ≤ 500 lines; heavy detail in `references/` one level deep\n"
p.write_text(t, encoding="utf-8")
print("lines:", t.count("\n") + 1)
