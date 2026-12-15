# Integrity watchdog — approval and alerting loop

A hash baseline over `authorized_keys`, the forced-command executor and its manifest is the durable
substitute where `chattr +i` is unavailable (see SKILL.md). This file covers the half that decides whether
the watchdog is trusted: **who may reset it, and how drift reaches a human.**

Three moves, separate programs:

1. **detect** — `bin/guard_watchdog.py` on the host; prints only on failure, silent when clean.
2. **approve** — a reset script that refuses without a named human approver.
3. **alert** — a poster that stays silent unless the drift signature changed.

## Never reset your own alert

A manifest bump you just made is *drift* to the watchdog. Deleting the baseline to silence it is self-approval and
disables the detector that makes the baseline worth having. Report instead, naming which part is yours ("the manifest
bump I made when adding the fallback engines") and which predates the session, then wait for an explicit approval
word before re-baselining. After the nod, reset and prove it: two consecutive watchdog runs must print nothing.

## Reset script contract

- `reset_integrity.sh "<approver> <evidence>"` — empty approver exits `2` with a REFUSED line, so the refusal is
  testable and shows up in cron logs as a number, not a sentence.
- One audit line per reset in `logs/integrity_approvals.log`: timestamp in local time, approver, the two run codes,
  and before → after hashes. The log, not the chat transcript, is the record.
- Ship it as a host script invoked by path (`ssh host 'bash /root/hermes_shared/bin/reset_integrity.sh ...'`); inline
  `ssh host 'rm …'` is refused as `ssh-any-delete` before it runs.

## Alert script contract

- Runs the watchdog itself; empty stdout ⇒ write `{"sig": "clean"}` to a state file, print one `silent:` line, exit 0.
- Non-empty ⇒ `sha256(stdout)[:12]` is the signature; post only when the signature differs from the saved one **or**
  the last post is older than 24 h; save `{sig, ts}` after posting. Same drift every 6 h must not spam the channel.
- Two dry modes pay for themselves: `--dry` (decide, do not post) and `--test` (force one post). They let you prove the
  channel and the dedupe without manufacturing fake drift in the real baseline.

## Cron on a UTC host

- The host is usually UTC while every deadline in the conversation is ICT: `00:05 ICT` is `5 17 * * *` UTC. Convert
  explicitly and say the conversion out loud in the report; `*/6` is safe only because 6 divides 24.
- Install with an idempotent script that greps `crontab -l` for the command string before appending — an inline
  `crontab -l | crontab -` over ssh is refused as `ssh-any-write`.
- Two jobs carry this loop: the watchdog alert every 6 h, and the quota `skipfile` refresh at local midnight so dated
  engine cuts expire on their own.

## Prove the loop in four states

1. **Drift** — write a junk hash into `.integrity_baseline.json` from the sandbox side (it lives in the shared
   directory, so no ssh write is involved).
2. Run the poster → expect a created message id.
3. Run it again immediately → expect silence quoting the saved signature.
4. **Restore** the real baseline and run again → expect `clean` in both the output and the state file.

A loop tested only in the clean state proves nothing: the failure path is the product.

## Delivering the alert

- Post with the bot token from the host `.env` and the channel id the ops seat already posts to. The API echo
  (created message object with its `id`) is the receipt; a bare "curl exited 0" is not.
- A hosted connector account is scoped to one server, so a channel in a different guild is refused at the connector
  layer. That is routing, not breakage: switch to the token path instead of reporting the channel as unreachable.
