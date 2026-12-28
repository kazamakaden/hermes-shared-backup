#!/usr/bin/env python3
"""install_upgrades.py — install crons for deadman / notify_router / skill_tel / proof_card (idempotent)."""
import os, pathlib, stat, subprocess

B = pathlib.Path("/root/hermes_shared/bin")
MARK = "# AK-UPGRADE-20261223"
LINES = [
    MARK,
    "30 0 * * * cd /root/hermes_shared && flock -n /tmp/nr_flush.lock python3 bin/notify_router.py flush >/dev/null 2>&1",
    "0 14 * * * cd /root/hermes_shared && flock -n /tmp/nr_flush.lock python3 bin/notify_router.py flush >/dev/null 2>&1",
    "*/15 * * * * flock -n /tmp/deadman.lock python3 /root/hermes_shared/bin/deadman.py >/dev/null 2>&1",
    "15 2 * * * cd /root/hermes_shared && flock -n /tmp/stel.lock python3 bin/skill_tel.py ingest >/dev/null 2>&1",
    "5 3 1 * * cd /root/hermes_shared && flock -n /tmp/proof.lock python3 bin/proof_card.py --post >/dev/null 2>&1",
]
for f in ("deadman.py", "notify_router.py", "skill_tel.py", "proof_card.py"):
    p = B / f
    if p.exists():
        os.chmod(p, p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
if MARK in cur:
    print("crons already installed")
else:
    new = cur.rstrip("\n") + "\n" + "\n".join(LINES) + "\n"
    r = subprocess.run(["crontab", "-"], input=new, capture_output=True, text=True)
    print("crontab install rc", r.returncode, r.stderr[:200])
n = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout.count("\n")
print("cron lines total:", n)
