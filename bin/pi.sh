#!/usr/bin/env bash
# pi.sh — เรียก Pi แบบ non-interactive ด้วยคีย์ env → /shared/kb/deepseek.key
# ใช้: bin/pi.sh "งาน" [workdir]  |  PI_MODEL=deepseek-flash bin/pi.sh "..."
set -uo pipefail
. /shared/bin/keylite.sh
K=$(keylite DEEPSEEK_API_KEY); [ -n "$K" ] && export DEEPSEEK_API_KEY="$K"
PROMPT=${1:?ต้องใส่ prompt}; DIR=${2:-$PWD}
cd "$DIR" || exit 1
exec pi --provider "${PI_PROVIDER:-deepseek}" --model "${PI_MODEL:-deepseek-flash}" --print "$PROMPT"
