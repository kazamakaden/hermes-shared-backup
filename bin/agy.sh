#!/usr/bin/env bash
# Antigravity CLI (agy) headless dispatch — frontend/script doer seat.
# usage: agy.sh [-C workdir] [-m mode] [-t timeout_s] "<prompt>"
#   default workdir: /root/hermes_shared/out/agy  mode: accept-edits  timeout: 300
# Requires: agy logged in as Google account (check: agy login --status)
set -uo pipefail
export PATH="$HOME/.local/bin:$PATH"
DIR="/root/hermes_shared/out/agy"
MODE="accept-edits"
TMO="${AGY_TIMEOUT:-300}"
while [ $# -gt 0 ]; do
  case "$1" in
    -C) DIR="$2"; shift 2;;
    -m) MODE="$2"; shift 2;;
    -t) TMO="$2"; shift 2;;
    *) break;;
  esac
done
mkdir -p "$DIR"; cd "$DIR" || exit 2
exec timeout "$TMO" agy -p "$*" --mode "$MODE" --dangerously-skip-permissions 2>&1
