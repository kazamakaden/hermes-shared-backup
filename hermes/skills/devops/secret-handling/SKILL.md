---
name: secret-handling
description: "Hand API keys/tokens safely: hand-off, repair, verify."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [secrets, credentials, api-keys, tokens, env, rotation, security]
    category: devops
    related_skills: [semgrep-security-scan, linux-server-hardening, hermes-agent]
---

# Secret Handling

Moving a credential from the user's head into a file, without it passing through chat
and without breaking the file it lands in.

## When to Use

- You are about to give the user a command that contains a token, key, or password.
- The user pastes a credential into chat.
- A `.env` or config file stopped parsing after an edit, or a service cannot read it.
- You need to confirm a secret is present without learning its value.
- The user cannot paste into a provider web/VNC console and needs SSH access to that box.
- A web account has to be signed in on a headless host and the user will not hand over cookies or a
  password — see `references/headless-browser-login.md` for the Xvfb + Chrome + noVNC route that lets them
  type it themselves, and `scripts/dump_chrome_cookies.py` for the proven extraction step (Chrome
  `--password-store=basic` → SQLite + `peanuts` AES decrypt → JSON the tool's `import-cookies` accepts).
  This route is proven end-to-end; offer it before asking for a cookie export.

## Rules (no exceptions)

- **Never put a masked placeholder inside a runnable command.** `***`, `<your-token>`,
  `sk-xxxx`, `${TOKEN}` in a copy-paste block gets pasted literally: `***` globs, `>>`
  appends, and the rest becomes one argument — that is exactly how a `.env` ends up with
  junk lines and a parser error. Hand over a command with the secret **absent** (below).
- **The chat transport may redact a key-shaped string for you.** An outgoing message carrying a full API key can
  arrive at the user rewritten to `***`, so a command you checked as complete lands broken — twice in a row is a
  transport symptom, not a user typo; stop re-sending and change the channel. File hand-off that survives it: write
  `VAR=value` into a mode-600 file under the shared path, verify length/prefix/tail (never the value), then have the
  user run `cat <file> >> /root/.hermes/.env` and delete the file once the consumer proves it works. This beats a
  paste-at-prompt only when the user cannot retype the key; prefer `read -rsp` when they can.
- **If you own the consumer, drop the `.env` step entirely.** Make the tool resolve the credential as
  `env var → /shared/kb/<name>.key` (strip a `NAME=` prefix if present, take the last non-empty line), then the
  owner's whole job is writing one line into one file and nothing has to be appended to `.env` afterwards. Do this
  whenever the owner is on a phone, asks to be reminded later, or has already failed one shell step — a two-command
  hand-off becomes a one-command hand-off, and the probe can be run the moment the file appears.
- **The owner's permission does not create a path to the secret.** "Go get the key yourself, I allow you" is not
  access: when the consumer runs in a container or sandbox and the key sits in the host's `.env`, the file is simply
  not there — check that boundary (`ls` the host path from where the consumer actually runs) before promising a fetch,
  and answer with the reverse hand-off instead: the owner writes one line into a shared file the consumer can read
  (`/shared/kb/<name>.key`, mode 600) and the tool resolves `env var → that file`. Producer line the owner runs, shaped
  so no key-shaped text appears in chat: `awk '/^NAME_API_KEY/{print}' /root/.hermes/.env | tail -1 > <shared>/kb/name.key`,
  then `chmod 600` and a `len=` check. One round trip, no secret in chat, and the probe can run the moment the file lands.
- **A credential pasted into chat is burned.** It is now in message history, session
  transcripts and gateway logs. Do not use it, do not repeat it, do not store it. Say
  plainly: revoke it, create a new one, and follow the hand-off below.
- **When the owner pastes keys and orders the test now, spend them once, in memory only.**
  He owns the accounts and has accepted the exposure; refusing the run helps nobody. Pass
  each value as an env var on the single command that needs it
  (`EXA_API_KEY=… python3 bin/deep_research.py --bench`), never into a result JSON, bench
  log, trace row, order file or shell profile — then state once in the same reply that it
  is burned and should be rotated. Verify the claim instead of asserting it
  (`grep -rlE 'tvly-|lk_|jina_|sk-' growth/ logs/` → no hits) before telling him nothing leaked.
- **Never print a secret.** Verification reads counts, lengths and booleans, never the
  value. Mask paths and matches when a command's output could echo one.
- **One secret, one home.** The value lives in `.env` (mode 600); `config.yaml` holds
  `${VAR_NAME}` and never the value.

## Hand-off the user can run unmodified

Let their own shell read the secret, so nothing secret appears in chat and no placeholder
needs editing:

```bash
read -rsp 'Paste token: ' TOK && printf 'SUPABASE_ACCESS_TOKEN=%s\n' "$TOK" \
  >> /root/.hermes/.env && chmod 600 /root/.hermes/.env && unset TOK
```

Adapt the variable name and path; keep the shape. If they are already logged into the
host, say so and drop the `ssh` prefix — a `<host>` placeholder in a command they paste
fails with `No such file or directory` and teaches them nothing.

For anything longer than one line, tell them to open the file in an editor rather than
paste a block.

## Presenting the commands (a formatting rule, not a nicety)

- **A fenced block holds commands only.** One command per line, no prose, no backticked
  fragments, no numbered commentary inside it. Pasting a chat message that mixes Thai
  explanation with commands puts the prose into bash (`ใกล้แล้วครับ: command not found`,
  `syntax error near unexpected token '('`), and the user then blames the tool. Put every
  sentence outside the fence.
- **One line at a time when the user is not fluent in a shell.** A multi-line paste makes bash
  show `>` continuation prompts; a single unmatched quote anywhere swallows the rest of the block
  (`unexpected EOF while looking for matching '`), so commands 3-5 never run and nothing says so.
  Send them numbered one-liners and say "paste one line at a time".
- **Never write `NAME=` immediately followed by the value or a quoted pattern in a hand-off command.**
  The transport rewrites key-shaped strings (`'^DEEPSEEK_API_KEY=<value>'` arrives as
  `'^DEEPSEEK_API_KEY=***` with the closing quote gone), so a grep you checked arrives broken. Read
  the value structurally instead: `export K=$(awk -F= '/^API_NAME/{print $2}' /root/.hermes/.env | head -1)`
  — the regex ends at the name, so nothing key-shaped is emitted — then prove presence with
  `echo "len=${#K}"` (never the value) before running the real command.

## SSH access when the provider console cannot paste

A web/VNC console frequently has no clipboard, and a public key is 100+ characters nobody will retype. Keep the
console step to one short line and move the long text through a channel where pasting works.

1. **Establish which account actually exists before prescribing anything.** Provider images usually ship `root`
   only — `ubuntu@` is the AWS convention and often does not exist, and sshd answers the same
   `Permission denied (publickey)` either way. Probe the offered methods
   (`ssh -o PreferredAuthentications=none <user>@<host>`) and try your own key against `root@<host>`: a JSON
   bridge reply or a shell banner means the key authenticated, so the remaining work is installing the *user's*
   key, not repairing sshd.
2. **A public key is not a secret.** It may travel through chat, a browser form or a paste site. The *private*
   key never may — one pasted private key is burned and must be replaced.
3. **Upload where pasting works, type a short URL where it does not.** From the user's own shell (PowerShell):
   `curl.exe -s -X POST --data-binary "@$env:USERPROFILE\.ssh\id_ed25519.pub" https://paste.rs` returns
   `https://paste.rs/<id>`; if that host refuses, `curl.exe -s -F "file=@$env:USERPROFILE\.ssh\id_ed25519.pub" https://0x0.st`
   returns a short URL the same way. The console line then costs ~60 characters:
   `python3 /root/hermes_shared/bin/add_ssh_key.py <url>`.
4. **Ship the helper script instead of an append command nobody can type.** It fetches the URL (or takes the key
   text), keeps only lines starting `ssh-ed25519` / `ssh-rsa` / `ecdsa-sha2-` / `sk-ssh-`, refuses anything else,
   creates `~/.ssh` 700 and the file 600, skips keys already present, and accepts `--dry-run` plus `--target <file>`
   so append and dedupe are proven against a temp file before `authorized_keys` is touched. `--user <name>` covers
   a non-root account (create that user first — `adduser --disabled-password --gecos "" <name>` — or the chown step
   fails with `invalid user`).
5. **Do not try to write `.ssh` yourself when the host agent runs behind a restricted bridge.** Paths under `.ssh`
   and `config.yaml` are denied by design; say so plainly and have the owner run the one console line instead of
   hunting for a bypass.
6. **Verify with a real login as that user** (`ssh <user>@<host> 'echo ok'`) — not by the file's timestamp, and not
   by the panel's "key added" toast.

## Verify without leaking

```bash
grep -c '^SUPABASE_ACCESS_TOKEN=' /root/.hermes/.env        # expect 1
awk -F= '/^SUPABASE_ACCESS_TOKEN=/{print "len=" length($2)}' /root/.hermes/.env
stat -c '%a %n' /root/.hermes/.env                          # expect 600
```

Then confirm the *consumer* is happy, not just the file: the warning disappears from the
next CLI invocation (`hermes ... 2>&1 | grep -c 'could not parse'` → 0), or a JSON-RPC
`initialize` against the remote service returns 200. A hand-off file gets the same check without
reading the value — `awk '{print "len=" length($0) " prefix=" substr($0,1,16) " tail=" substr($0,length($0)-5)}' <file>`
— expect one line, the right length and the expected prefix. If the consumer still answers
`invalid_api_key` after the user has said "done" twice, `grep -c '\*\*\*' <target file>`: a literal `***`
line proves the redaction was what landed, and re-sending the identical command cannot fix it — switch to
the file hand-off above.

## Indirection into config

```bash
hermes config set "mcp_servers.<name>.headers.Authorization" 'Bearer ${MY_TOKEN}'
```

Single-quote so your shell does not expand the reference; Hermes stores the literal
`${MY_TOKEN}` and resolves it from `.env` at read time. Never hand-edit `config.yaml`.

## Repairing a corrupted `.env`

The file is usually not lost — recover the value from the mangled line and rewrite one
clean line, printing nothing:

```bash
cd /root/.hermes && cp -a .env .env.bak.$(date -u +%Y%m%dT%H%M%SZ)
```

```python
import re
p = "/root/.hermes/.env"
src = open(p).read().splitlines()
tok, junk, keep = None, 0, []
for ln in src:
    m = re.search(r"sbp_[A-Za-z0-9]{20,}", ln)      # adapt the prefix to the provider
    if m:
        tok = m.group(0)
    bad = ("SUPABASE_ACCESS_TOKEN" in ln and ("***" in ln or ">>" in ln)) or ln.strip().startswith("printf")
    if bad:
        junk += 1
        continue
    keep.append(ln)
out = [l for l in keep if not l.startswith("SUPABASE_ACCESS_TOKEN=")]
if tok:
    out.append("SUPABASE_ACCESS_TOKEN=" + tok)
open(p, "w").write("\n".join(out).rstrip("\n") + "\n")
print("junk_removed:", junk, "token_recovered:", bool(tok), "len:", len(tok or ""))
```

Then `chmod 600`, re-run the verification above, and confirm the reader parses it. Keep
the backup until rotation is done, then delete it — a backup is a second copy of the
secret.

## Rotation

- **Diagnose dead vs throttled before rotating.** `429 RESOURCE_EXHAUSTED` / `rate limit` means the key is fine and the quota is spent — wait for the reset or switch provider; rotating there burns a working key and leaves the real cause in place. `invalid_api_key` / `401` means the credential itself is gone (revoked, deleted, mistyped, or a copy that lost characters). One unauthenticated `GET /models` with the key separates the two in a single call, and logging both error strings from the failover chain is what makes the distinction visible later.
- Order: create new → write it into `.env` → verify the consumer works → **then** revoke
  the old one. Revoking first takes the service down while you debug.
- After rotation, delete `.env.bak.*`, purge caches that captured the old value, and
  re-scan (`gitleaks dir … --redact`) to confirm nothing still carries it.
- A committed or pasted secret is compromised even after you delete the line; only
  revocation fixes it.

## Auditing a credential dump the user pasted

Run `python3 scripts/credential_export_audit.py <export>.csv` for the counts/families/money-service table below —
it prints lengths and reuse status only, never a password value.

A password-manager export pasted into chat is a breach, not a document to summarise. The useful output is a
risk picture plus an order of work — **without printing a single value**.

1. Say once that the file is burned (message history, transcripts, gateway logs, caches) and that rotation is the
   only fix, then move on. Repeating it every turn reads as nagging.
2. Audit in counts, never values: total rows, unique passwords, how many accounts the top five passwords cover,
   length bands (`<10` chars), all-digit counts, and **families** — passwords sharing a substring such as a birth
   date or an ID number. Families show the habit and leak nothing.
3. Map rows to **money-bearing services** by hostname keyword (`bank`, `broker`, `forex`, `crypto`, `shop`,
   `cloud`, `supabase`, `loan`) and report per row: user, password length, `reuse | weak | ok`. That is enough to
   prioritise; the value is never needed.
4. Write the report to a file the user opens (`chmod 600`) with a ranking: delete the pasted message → recovery
   root (email / Google) → brokers and exchanges → shops with cards on file → cloud dashboards and API keys →
   everything else swept over the following weeks. OAuth client secrets and SMTP passwords found in the export are
   their own line items: rotate them at the provider.
5. Delete your own temp copy. A read-only cache mount under `~/.hermes/cache/documents/…` cannot be removed from
   the sandbox — give the user the exact `rm -rf` path instead of claiming it is gone.
6. For replacements, generate with `secrets` into a mode-600 file under a shared path, tell the user to install
   then `shred -u`, and never paste a generated password into chat.

Do not recommend blanket "change every password tonight": rank by money at risk and stop at the top five, or the
user abandons the whole list. Delete the leaked message first when it was posted to Discord; the bot usually lacks
`MANAGE_MESSAGES` (`403 Missing Permissions`), so that click is the user's — offer to retry only if they volunteer
the permission. Accept the owner's own exceptions (no balance in the broker, a dead student mailbox) but name the
single consequence that keeps their choice unsafe — a recovery email still attached to GitHub — and hand them the
zero-effort fix (swap the recovery email) instead of re-arguing the whole list.

## Pitfalls

- **Appending a second line for the same variable is only safe when the reader keeps the last value.** A looping
  Python reader that overwrites on each match is last-wins (so an append works), but some loaders keep the first
  occurrence — then the dead key silently wins and the new one looks ignored. Confirm the reader's semantics before
  appending, prefer replacing the line when unsure, and remember that a duplicate means the revoked key is still
  sitting in the file and in every backup.

- **`export` outlives the command that needed it.** The terminal session persists between calls, so an
  exported key is still readable by every later command — and shows up in a stray `env`, `set -x` trace or a
  child process dump. Prefer per-command assignment (`KEY=… cmd`) and `unset KEY` in the same call; then check
  the count (`env | grep -c _API_KEY` → 0) before reporting the cleanup done.
- **Echoing the token in a tool result.** A `cat .env`, an unmasked `grep`, or `--json`
  without `--redact` puts it in the transcript permanently.
- **Assuming the file's only problem is the secret line.** A parse error can be any junk
  line; count total lines before and after so the repair is attributable.
- **World-readable secret files.** 644 on `.env`, `token.json` or an OAuth client secret is
  a finding even when nothing leaked; check modes whenever you audit secrets.
- **Placeholders in commands the user runs** — the single most destructive mistake in this
  skill. If a command cannot be written without a placeholder, write a different command.
- **Reporting a fixed perm instead of verifying it**: re-`stat` after `chmod`, and say
  which files changed.
