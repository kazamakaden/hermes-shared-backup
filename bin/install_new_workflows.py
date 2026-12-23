#!/usr/bin/env python3
"""install_new_workflows.py — add crons for devlog / life_vault / study_coach / crm_lite (idempotent)."""
import os, pathlib, stat, subprocess

B = pathlib.Path("/root/hermes_shared/bin")
MARK = "# AK-WORKFLOWS-20261223"
LINES = [
    MARK,
    "0 14 * * 0 cd /root/hermes_shared && flock -n /tmp/devlog.lock python3 bin/devlog.py >/dev/null 2>&1",
    "0 1 * * * cd /root/hermes_shared && flock -n /tmp/lifevault.lock python3 bin/life_vault.py check >/dev/null 2>&1",
    "30 1 * * * cd /root/hermes_shared && flock -n /tmp/studycoach.lock python3 bin/study_coach.py daily >/dev/null 2>&1",
    "5 1 * * * cd /root/hermes_shared && flock -n /tmp/crm.lock python3 bin/crm_lite.py check >/dev/null 2>&1",
]
for f in ("devlog.py", "life_vault.py", "study_coach.py", "crm_lite.py"):
    p = B / f
    if p.exists():
        os.chmod(p, p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
if MARK in cur:
    print("crons already installed")
else:
    new = cur.rstrip("\n") + "\n" + "\n".join(LINES) + "\n"
    r = subprocess.run(["crontab", "-"], input=new, capture_output=True, text=True)
    print("crontab rc", r.returncode, r.stderr[:200])
print("cron lines:", subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout.count("\n"))
