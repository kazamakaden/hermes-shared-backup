# Credentials, `.env` handoff and repair

Rules for getting a secret from the user into `.env` without leaking it or corrupting the file.

## Never accept a secret in chat

When a user pastes a token or key into the conversation, it is compromised the moment it appears:
chat history, session store, gateway logs, every member who can read the channel. Do **not** use it,
do not repeat it, do not "just test it quickly". Say plainly that it must be revoked, and give the
rotation path (where to revoke, where to create the new one) before doing anything else.

Verifying that a newly set secret landed is fine — verifying the leaked value is not progress.

## Never hand over a command containing a masked or placeholder secret

This is the highest-cost mistake in this whole area. A command like

```bash
printf 'VENDOR_TOKEN=*** 'sbp_REAL_VALUE' >> /root/.hermes/.env
```

or one that still contains `<your-host>` gets **pasted literally**. The shell globs `***`, the
redirection text is absorbed as a `printf` argument, and instead of an env line you get a corrupted
file: junk lines, a `python-dotenv could not parse statement starting at line N` error on every
`hermes` invocation, and a bot that may fail its next restart.

- If you cannot show the real value (you usually can't, and shouldn't), **do not show a command**.
- Give a paste-free form instead, run in the user's own shell, which reads the secret interactively:
  ```bash
  read -rsp 'token: ' T && printf 'VENDOR_TOKEN=%s\n' "$T" >> /root/.hermes/.env && chmod 600 /root/.hermes/.env && unset T
  ```
- Or describe the edit: "open `/root/.hermes/.env`, add one line `VENDOR_TOKEN=<value>`, save."
- Placeholders in *explanatory* prose are fine. Placeholders inside a fenced command block are not.

Check whether the user is already at a shell on the target host (prompt like `root@vps…#`) — if so,
drop the `ssh …` prefix entirely; a placeholder hostname is what breaks the copy-paste.

## Verify a secret landed without revealing it

```bash
grep -c '^VENDOR_TOKEN=' /root/.hermes/.env          # expect 1, no duplicates
awk -F= '/^VENDOR_TOKEN=/{print length($2)}' /root/.hermes/.env   # plausible length only
stat -c %a /root/.hermes/.env                        # 600
```

Report booleans and counts. Never `cat`, `grep` without masking, or echo the value — tool output is
context, context is transcript.

## Repair a corrupted `.env`

Symptom: `python-dotenv could not parse statement starting at line N` printed by any `hermes` command.

1. **Back up first**, always: `cp -a .env .env.bak.$(date -u +%Y%m%dT%H%M%SZ)`.
2. Recover the secret by pattern from the junk line, in code, without printing it: match
   `r'sbp_[A-Za-z0-9]{20,}'` (or the vendor's prefix) and keep it in a variable.
3. Drop only the lines matching the corruption shape (`NAME` + `***`, `>>`, or a line starting with
   `printf`), remove any existing `NAME=` line, then append one clean `NAME=<value>` line.
4. `chmod 600 .env`.
5. Prove the file parses: re-run any `hermes` subcommand and confirm the parse warnings are gone.
   The host's system `python3` often lacks `python-dotenv` — the CLI's own loader is the real test,
   so do not conclude anything from `ModuleNotFoundError: dotenv`.
6. Report what was removed and that the secret was recovered — do not report the secret.

## Secrets live in `.env`, references live in config

`config.yaml` holds `${VAR}` references (expanded from `.env` at load), never literals. That keeps the
secret in one file with 600 perms and makes it rotatable by editing one line.
