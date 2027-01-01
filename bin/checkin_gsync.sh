#!/usr/bin/env bash
# checkin_gsync.sh [EV ...] — run the attendance → Google Sheet sync with the Hermes venv python
set -uo pipefail
PY=$(python3 - <<'PY'
import json, glob, os
cands = sorted(glob.glob("/root/.hermes/installs/*/facts.json"), key=os.path.getmtime)
if cands:
    d = json.load(open(cands[-1]))
    print(d["packages"]["venv"]["environment"] + "/bin/python")
PY
)
[ -x "$PY" ] || { echo '{"ok": false, "error": "venv python not found"}'; exit 1; }
exec "$PY" /root/hermes_shared/bin/checkin_gsheet_sync.py "$@"
