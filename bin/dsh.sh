#!/usr/bin/env bash
# dsh.sh — เรียก DeepSeek Harness แบบ headless (งานวางแผน/คิดโครง) ด้วยคีย์ env → /shared/kb/deepseek.key
# ใช้: bin/dsh.sh "งาน" [workdir]  |  DSH_PROFILE=tui bin/dsh.sh "..."
set -uo pipefail
. /shared/bin/keylite.sh
K=$(keylite DEEPSEEK_API_KEY)
[ -n "$K" ] || { echo "[dsh] ไม่มีคีย์ DEEPSEEK_API_KEY (env หรือ /shared/kb/deepseek.key)" >&2; exit 9; }
export DEEPSEEK_API_KEY="$K"
PROMPT=${1:?ต้องใส่ prompt}; DIR=${2:-$PWD}
cd "$DIR" || exit 1
exec dsh headless "$PROMPT"
