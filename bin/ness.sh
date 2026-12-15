#!/usr/bin/env bash
# ness.sh — เรียก Ness แบบ one-shot ด้วยคีย์ env → /shared/kb/deepseek.key
set -uo pipefail
. /shared/bin/keylite.sh
K=$(keylite DEEPSEEK_API_KEY); [ -n "$K" ] || { echo "[ness] ไม่มีคีย์" >&2; exit 9; }
PROMPT=${1:?ต้องใส่ prompt}; DIR=${2:-$PWD}
cd "$DIR" || exit 1
exec ness --print --model "${NESS_MODEL:-deepseek-flash}" \
  --base-url "${NESS_BASE_URL:-https://api.deepseek.com/v1}" --api-key "$K" "$PROMPT"
