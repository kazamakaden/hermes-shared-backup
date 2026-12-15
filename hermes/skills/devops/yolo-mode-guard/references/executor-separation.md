# Executor separation — moving the trust boundary off the regex

Use when the agent holds credentials it must not be able to misuse: an ssh key to the host, an `.env` with provider keys, or write access to its own guard. The regex guard covers mistakes; this covers an agent that is fully compromised (prompt injection, a bad model turn, a third party driving it).

## Shape

```
agent (container, no usable shell on host)
   -- ssh -->  sshd host  -- forced command -->  /usr/local/sbin/host_exec.py
                                                  op=put     write under /root/hermes_shared/<sub>/ only
                                                  op=read    read under /root/hermes_shared (never .env/.ssh/config.yaml)
                                                  op=run     only script names whose sha256 matches manifest
                                                  op=status  a fixed handful of read-only commands
```

## Build order

1. **Backup first:** `cp -a /root/.ssh/authorized_keys /root/.ssh/authorized_keys.bak-$(date +%s)` and record its sha256. Rollback is restoring that file.
2. **Write the executor outside every writable mount.** `/usr/local/sbin/host_exec.py`, `chown root:root`, `chmod 500`. Placing it under a bind-mounted data directory defeats the whole design — the agent can rewrite it into `os.system("sh")`.
3. **Read the request from `SSH_ORIGINAL_COMMAND`**, not argv, and cap it (64KB). Validate `op` against an enum, reject `..`, cap payload size, allow only expected extensions on `put`.
4. **`op=run` takes a NAME, not a path**, resolved against `/usr/local/sbin/host_exec.manifest` (root-owned) with a sha256 per entry; run via `subprocess.run([python, path, *args])` — never through a shell. Otherwise the agent uploads a script and asks the executor to run it, which is root for free.
5. **Deny-list the read surface explicitly:** `.env`, `.ssh/`, `config.yaml`, anything outside the data directory.
6. **Attach the forced command to the agent's key only:**
   `command="/usr/local/sbin/host_exec.py",no-pty,no-port-forwarding,no-agent-forwarding,no-X11-forwarding`
7. **Freeze the pivots:** `chattr +i` on `authorized_keys`, the executor, and the manifest — otherwise the agent appends its own key with no forced command and the design is void. Confirm with `lsattr` that the `i` column is actually set; on container hosts (LXC drops `CAP_LINUX_IMMUTABLE`) the command exits without visibly failing and the flag never lands (`--------------e-------` = extents only). When `i` is absent, use `chmod 500` plus a hash-baseline watchdog: store sha256 of `authorized_keys`, the executor and the manifest in a file the agent can only read, and have the periodic check alert on any drift. Baseline-on-first-run, alert on change.
8. **Log every call** (op, path, result, uid) to a file the agent cannot write.

## Sequencing trap (it bites at the end, not the start)

The step that hands the key over is the last step you can still act on from the inside. Once the forced command is live, the agent can only `put`/`read`/`run`/`status` inside the data dir — no `/usr/local/sbin`, no `/etc/cron.d`, no `chattr`, no `config.yaml`, no `crontab`. So:

- Install the self-heal job, patch it for immutable files, and freeze everything **before** the key is forced — or accept that the user finishes the install in their own shell.
- A self-heal that copies `authorized_keys` back will silently fail while the file is `chattr +i`: unlock, restore, re-lock. Test the restore path with the freeze applied.
- Test every op that leaves the host (posting to chat, webhooks, uploads) before freezing. A backend rejection (403/404) is indistinguishable from a guard bug once you cannot edit the executor. Concrete trap: a `urllib` POST to the Discord API returns `403 Forbidden` with a valid bot token unless the request carries a `User-Agent` header — set one before you trust the op.
- Verified-good ops on this pattern: `ping`, `status`, `read`, `put`, `run` (hash-pinned), `post` (with `User-Agent`), rejects for `.env`/outside-path/bad-op/plain-shell. After the pin is live, editing any pinned script makes `op=run` answer `hash mismatch (tampered)` — that is the approval loop working; the owner re-runs the installer to re-pin.


## Verification set (all must pass before you call it done)

- `ssh host 'rm -rf <data-dir>'` → refused (not an op)
- `ssh host 'cat /root/.hermes/.env'` → refused
- `put` a `.md` into the data dir → success
- `put` into `/root/.hermes/` → refused
- `run` an approved script (hash matches) → success
- `run` the same script with one byte changed → refused
- `read` a status file in the data dir → success
- plain `ssh host date` → routed through `status`, never raw

## Costs to state before starting

- The agent loses the ability to set cron, edit config, or post to chat from the host unless each becomes an op. Autonomy drops; safety rises. Say this out loud before the user picks the option.
- New host-side scripts need a manifest update by the user — deliberate friction, not a bug.
- A read-only data mount (the cheaper option) breaks any workflow that writes reports or caches; check that first before proposing it.

## Review prompts that found real holes

Ask a second model, with the plan and the mount/permission facts in the order, for three failure points in this exact format: `RISK: <failure> | <fix>`. The recurring answers that mattered: executor inside a writable mount; `run` accepting agent-supplied paths; `authorized_keys` left mutable; JSON forwarded into a shell string.
