#!/usr/bin/env python3
"""pause_extra_crons.py — comment out cron lines for non-study/coding automations (keep study_coach + core ops)."""
import subprocess, time, pathlib

SH = pathlib.Path("/root/hermes_shared")
PAUSE = ["health_log.py", "bill_watch.py", "crm_lite.py", "radar.py", "devlog.py",
         "life_vault.py", "decision_ledger.py"]
cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
(SH / "growth" / f"crontab_backup_{time.strftime('%Y%m%d_%H%M')}.txt").write_text(cur)
out = []
changed = []
for line in cur.splitlines():
    s = line.strip()
    if s and not s.startswith("#") and any(p in line for p in PAUSE):
        out.append("#PAUSED " + line)
        changed.append(s[:120])
    else:
        out.append(line)
new = "\n".join(out) + "\n"
r = subprocess.run(["crontab", "-"], input=new, capture_output=True, text=True)
print("rc", r.returncode, r.stderr[:200])
print("paused", len(changed))
for c in changed: print("  ", c)
print("active cron lines:", sum(1 for l in new.splitlines() if l.strip() and not l.strip().startswith("#")))
