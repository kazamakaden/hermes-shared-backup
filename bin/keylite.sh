#!/usr/bin/env bash
# keylite.sh — หาคีย์แบบ env → /shared/kb/<name>.key (ตัด NAME= ออก เอา non-empty บรรทัดสุดท้าย)
# source แล้วเรียก keylite <VARNAME>
keylite() {
  local name="$1" f="/shared/kb/${1,,}.key" val=""
  val="${!name:-}"
  if [ -z "$val" ] && [ -f "$f" ]; then
    val=$(grep -v '^\s*$' "$f" | tail -1)
    case "$val" in *"${name}="*) val="${val#*${name}=}" ;; esac
    val="${val%%[[:space:]]*}"
  fi
  printf '%s' "$val"
}
