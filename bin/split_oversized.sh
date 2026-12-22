#!/bin/bash
set -euo pipefail
S=$HOME/.hermes/skills
B=/root/hermes_shared/backups/skills_before_split_$(date +%Y%m%d-%H%M).tar.gz
mkdir -p "$(dirname "$B")"
tar czf "$B" -C "$HOME/.hermes/skills" autonomous-ai-agents/claude-code autonomous-ai-agents/coding-team creative/claude-design creative/humanizer creative/p5js
echo "backup: $B"

python3 /root/hermes_shared/bin/skill_split.py "$S/creative/p5js/SKILL.md" \
  "Critical Implementation Notes" --out references/implementation-notes.md

python3 /root/hermes_shared/bin/skill_split.py "$S/creative/humanizer/SKILL.md" \
  "PERSONALITY AND SOUL" "CONTENT PATTERNS" "LANGUAGE AND GRAMMAR PATTERNS" "STYLE PATTERNS" \
  "COMMUNICATION PATTERNS" "FILLER AND HEDGING" "STYLE, RHYTHM, AND RHETORIC PATTERNS" \
  --out references/patterns.md

python3 /root/hermes_shared/bin/skill_split.py "$S/creative/claude-design/SKILL.md" \
  "Deck Rules" "Prototype Rules" "Variation Rules" "Tweakable Designs in CLI/API Mode" \
  "Slop Diagnostic: Score Before You Fix" "Typography" "Color" "Layout and Composition" \
  "Motion" "Images and Icons" --out references/design-details.md

python3 /root/hermes_shared/bin/skill_split.py "$S/autonomous-ai-agents/claude-code/SKILL.md" \
  "Complete CLI Flags Reference" "Settings & Configuration" "Interactive Session: Slash Commands" \
  "Interactive Session: Keyboard Shortcuts" "Custom Subagents" "Hooks — Automation on Events" \
  --out references/cli-details.md

python3 /root/hermes_shared/bin/skill_split.py "$S/autonomous-ai-agents/coding-team/SKILL.md" \
  "TEAM RESEARCH (second squad)" "TEAM CODING (Kamin's VPS)" \
  "Prove an engine claim with one order and one canonical test" \
  "Delivery gate: run the checker before any copy or report ships" \
  --out references/team-details.md

python3 /root/hermes_shared/bin/skill_lint.py 2>&1 | grep -E "ERR=\['" || echo "NO ERRORS LEFT"
python3 /root/hermes_shared/bin/skill_lint.py 2>&1 | tail -1
