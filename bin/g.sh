#!/usr/bin/env bash
# g.sh — Google Workspace CLI (บังคับ IPv4, รองรับหลายบัญชี)
# usage: g.sh [-a account] <service> <command> [args...]
#   -a udontech  = บัญชีโรงเรียน 69319010015@udontech.ac.th
#   (ไม่ใส่ -a)  = บัญชี Gmail ส่วนตัว (default)
# ตัวอย่าง: g.sh -a udontech gmail search "is:unread" --max 5
#           g.sh calendar list
set -uo pipefail
ACCT=default
if [ "${1:-}" = "-a" ]; then ACCT="${2:?account}"; shift 2; fi
PY=$(ls -d /root/.hermes/tools/python-3.14.9*/bin/python3.14 | head -1)
cd /root/.hermes/hermes-agent || exit 2
export PYTHONPATH=/root/.hermes/hermes-agent
export HERMES_HOME="/root/.hermes/gaccounts/$ACCT"
[ -f "$HERMES_HOME/google_token.json" ] || { echo "no token for account $ACCT (มี: $(ls /root/.hermes/gaccounts))" >&2; exit 4; }
exec "$PY" /root/hermes_shared/bin/gapi.py "$@"
