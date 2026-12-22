#!/usr/bin/env python3
"""_retire_openrouter.py — ถอด OPENROUTER ออกจาก team.sh + dead.txt (Kamin 20 ธ.ค.: ไม่ใช้แล้ว)"""
import pathlib
B = pathlib.Path("/root/hermes_shared")
p = B / "bin/team.sh"
s = p.read_text(encoding="utf-8")
block = ('printf "%-9s %-12s %-30s " "OPENROUTER" "failover" "OpenRouter free models"; \\\n'
         '  [ -n "${OPENROUTER_API_KEY:-}" ] && echo "OK key=yes" || echo "NO KEY (ฟรี 25+ โมเดล)"\n')
if block in s:
    p.write_text(s.replace(block, "", 1), encoding="utf-8")
    print("team.sh: OPENROUTER row removed")
else:
    print("team.sh: block not found (already removed?)")

d = B / "growth/quota/dead.txt"
lines = [l for l in d.read_text(encoding="utf-8").splitlines() if l.strip()]
if not any(l.startswith("openrouter|") for l in lines):
    lines.append("openrouter|PERMANENT Kamin 20 ธ.ค.: ไม่ใช้แล้ว (FIRE 15 พ.ย. rework 4 งาน)")
    d.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("dead.txt: openrouter PERMANENT")
else:
    print("dead.txt: already there")
print(d.read_text(encoding="utf-8").strip())
