# "Is the team working / what's new?" — answer from evidence

The question comes as "how was working", "got something new yet", "is the team doing anything".
Answering from the cron list alone is how a never-run job gets reported as work done.

## Sequence (each step answers a different part)

1. `date` — fix "now" first; the user's clock is usually ICT (UTC+7), the jobs' may not be.
2. Running work: `ps -eo pid,etime,cmd | grep -Ei "team.sh|handoff|research.py|b2b|order_runner"`. Empty means
   idle — say *since when*, not just "idle".
3. Last activity, from the filesystem rather than the schedule:
   `find /shared -type f -newermt "<cutoff>" -not -path './.git/*' -printf "%TH:%TM %p\n" | sort -r | head -20`.
4. `tail -15 growth/ledger.md` — what was actually produced, with engine and cost per row.
5. `python3 bin/quota_guard.py status` and `cat growth/quota/dead.txt` — which engines can still answer right now;
   a killed engine changes what is worth proposing next.
6. `cronjob_manage(action='list')` — `last_status` / `last_run_at` per job. `last_run_at: null` means **never
   fired**, not "scheduled and fine". Read `next_run_at`'s offset: jobs created without a timezone carry `+00:00`,
   so a job named 08:00 can fire at 15:00 ICT — flag that instead of assuming the name is the time.
7. `tail -8 bench/regression.log` — reproducibility alerts (a suite that dropped to ~95% is the watchdog working).

## Report shape

Four parts, in this order: what finished (with the numbers) · what is running now or idle since HH:MM · the one
thing blocked on the user (a single decision, not a list) · the live risk (dead engine, quota wall, UTC-mislabeled
cron). Keep it to the findings — the user asked for status, not a tour of the tooling.
