#!/usr/bin/env bash
# g.sh — Google Workspace CLI (บังคับ IPv4, รองรับหลายบัญชี)
# usage: g.sh [-a account] <service> <command> [args...]
#   -a udontech  = บัญชีโรงเรียน 69319010015@udontech.ac.th
#   (ไม่ใส่ -a)  = บัญชี Gmail ส่วนตัว (default)
# python: ใช้ venv ของ Hermes (อ่านจาก facts.json ของ install ปัจจุบัน) แล้ว fallback tools python
set -uo pipefail
ACCT=default
if [ "${1:-}" = "-a" ]; then ACCT="${2:?account}"; shift 2; fi
PY=""
FACTS=$(ls -t /root/.hermes/installs/*/facts.json 2>/dev/null | head -1)
if [ -n "$FACTS" ]; then
  PY=$(/usr/bin/python3 -c "import json;d=json.load(open('$FACTS'));print(d['packages']['venv']['environment']+'/bin/python')" 2>/dev/null || true)
fi
if [ ! -x "${PY:-}" ]; then
  PY=$(ls -d /root/.hermes/tools/python-3.14.9*/bin/python3.14 2>/dev/null | head -1)
fi
cd /root/.hermes/hermes-agent || exit 2
export PYTHONPATH=/root/.hermes/hermes-agent
export HERMES_HOME="/root/.hermes/gaccounts/$ACCT"
[ -f "$HERMES_HOME/google_token.json" ] || { echo "no token for account $ACCT (มี: $(ls /root/.hermes/gaccounts))" >&2; exit 4; }
exec "$PY" /root/hermes_shared/bin/gapi.py "$@"
