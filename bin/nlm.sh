#!/usr/bin/env bash
# nlm.sh — wrapper สำหรับ NotebookLM (Gemini Notebook) CLI ใน venv แยก
# usage: nlm.sh login | list | create "ชื่อ" | ask "คำถาม" | auth check
set -uo pipefail
BIN=/root/.local/venvs/nlm/bin/notebooklm
[ -x "$BIN" ] || { echo "notebooklm CLI not installed (venv: /root/.local/venvs/nlm)" >&2; exit 3; }
exec "$BIN" "$@"
