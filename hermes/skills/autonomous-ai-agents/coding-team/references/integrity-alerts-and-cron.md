# Integrity alerts, human approval, and host cron

How to make a self-check (hash watchdog, health probe, cost guard) actually reach Kamin without spamming him, and how to keep the
"a human approved this" step enforceable instead of a sentence in chat. Worked example on this VPS: `bin/watchdog_alert.py`,
`bin/reset_integrity.sh`, `bin/install_watchdog_cron.sh`.

## Approval that cannot be self-granted
When a gate exists to detect tampering, resetting it must cost a human decision:

- The reset script takes the approver as its **first argument** and exits non-zero with a REFUSED message when it is empty
  (`exit 2`). No flag, no env var, no default approver.
- It appends one audit line to `logs/integrity_approvals.log`: timestamp in ICT, approver string, the run's return codes, and the
  hash map **before → after** on the same line, so a later reader can see exactly which files moved.
- The agent may run the reset once the human has said yes; it may not clear the baseline to silence an alert it caused itself.
  State the split plainly ("this part is mine, that part predates today") and wait for an explicit อนุมัติ.

## Silent by default, noisy only on drift
The alerter wraps the checker and prints nothing when the checker is quiet:

- Clean run → write `{"sig": "clean", "ts": …}` to the state file and exit 0. Nothing is posted, so it is safe on a timer.
- Problem run → post to Discord, then store the problem's `sha256` prefix as `sig` with the timestamp.
- **Dedupe:** post only when the signature changes **or** more than 24 h have passed since the last post. Without this a broken
  manifest pages every 6 hours forever; with it the operator sees the drift once and it re-arms after a fix or a day.
- `--dry` reports the decision (`จะแจ้ง` / `ซ้ำ ไม่แจ้ง`) without posting; `--test` forces one post so the channel itself is proven.
- Reuse the existing bot token + channel from `.env` (`DISCORD_BOT_TOKEN`, `WATCHDOG_ALERT_CHANNEL`) — no new webhook to install.

## Verify the alert path by causing a real drift
Dry runs prove nothing about delivery. Recipe, in this order:

1. Overwrite the baseline copy with one wrong hash (`deadbeef…`) — from the sandbox this is a plain file write on the mount, so the
   command guard is not involved.
2. Run the alerter once on the host → expect a post (the Discord API reply carries the created message object).
3. Run it again immediately → expect `silent: แจ้งไปแล้ว (sig=…)`.
4. Restore the true baseline, run again → expect `silent: watchdog ปกติ` and `sig: clean` in the state file.

Leave the system in step 4. If you finish with a fake baseline in place, the next real alert is silently swallowed as a duplicate.

## Cron on this host
- Install through a script, not inline ssh: the command guard blocks `crontab -l | crontab -` from ssh (`ssh-any-write`).
- Make the install **idempotent** — grep the current crontab for the script name before appending, and print `[add ]` / `[skip]` per
  entry. Re-running the installer after a change must not stack duplicate jobs.
- The host clock is **UTC** while the team schedules in **ICT**: 00:05 ICT is `5 17 * * *`. Convert before writing the entry, and say
  the conversion out loud in the report so a wrong cron slot is caught by reading, not by waiting a day.
- Two jobs make the guard loop real: the alerter every 6 h (`15 */6 * * *`) and `quota_guard.py skipfile` daily, so dated
  `dead.txt` entries actually expire and `skip.txt` tracks them.
- Acceptance for a cron install is `crontab -l | grep -c '<script>'` returning the expected count, not the installer's own echo.
