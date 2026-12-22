---
name: linux-server-hardening
description: "Use when hardening or auditing a remote Linux VPS."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [ssh, hardening, ufw, fail2ban, vps, audit, sysadmin, devops]
---

# Remote Linux Server: Access, Audit, Hardening

Get onto a box you were handed, find out what is actually exposed, lock it down
without locking yourself out, and prove every change with a fresh connection.

## When to Use

- User gives an IP / VPS / "my server" and asks how to connect, or to "check it out".
- "Harden this VPS", "disable password login", "set up a firewall", "brute force hitting us".
- Auditing users, authorized_keys, listening ports, or failed logins on a host.
- An admin UI (Portainer, Grafana, phpMyAdmin) is published on a public port.

## Procedure

1. **Characterize from outside first, before touching credentials.** PTR, block
   owner via RDAP, and the SSH banner (which reveals OpenSSH + distro version):
   see `references/ssh-audit-and-access.md`. This grounds claims like "Ubuntu 24.04"
   and "InterServer-owned" in evidence instead of a guess.
2. **Access without guessing.** Never try passwords or default users. Ask the user
   to append your sandbox public key (`cat ~/.ssh/id_ed25519.pub`) to
   `~/.ssh/authorized_keys` with mode 600, then confirm by logging in once. Probe
   with `ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new` so a failure is
   immediate and non-interactive.
3. **Audit in 2–3 batched calls**, not one call per fact: identity/OS/uptime/IPs,
   then users + keys + effective `sshd -T`, then ports/disk/docker/auth-log/ufw.
   Batch commands live in `references/ssh-audit-and-access.md`.
4. **Harden in dependency order** — keys, then firewall, then fail2ban, then sshd.
   Getting this wrong is how boxes get cut off.
   - Back up `authorized_keys` (`cp -a ... .bak.$(date +%Y%m%d-%H%M%S)`) before rewriting it.
   - Enable ufw **before** fail2ban (its `banaction = ufw` needs a working ufw).
   - Disable password auth **last**, only after key login is proven.
   Ready-to-paste configs: `references/sshd-ufw-fail2ban.md`.
5. **Verify each change from a new connection**, not from the session that made it:
   key login still works, password-only auth is refused, and an external port
   probe from your side shows exactly the intended ports open.
6. **Report as counts + evidence.** "1 user (root), 2 keys, 2 public ports, 323
   failed logins in 24h" beats prose, and end with the items still open.

## Monitoring the box without building a dashboard

Inventory before authoring anything: `docker ps --format '{{.Names}}\t{{.Image}}\t{{.Ports}}'`, `ss -tlnp`, `docker images`, `df -h /`, `command -v glances netdata cockpit`. An admin UI that is already running (Portainer on `127.0.0.1:9000`) covers container inspection and destructive container/volume/image actions; publish the tunnel line, not the build. The same holds for the Hermes dashboard (`hermes dashboard --no-open`, `127.0.0.1:9119`, flags `--port` / `--host`, and `--host 0.0.0.0` requires an auth provider) and `glances -w` on 61208: every one of them is reached with `ssh -L <port>:127.0.0.1:<port> root@<host>`, never by widening the bind.

For host CPU/RAM/disk graphs, `glances` in web mode — three steps that actually work:

```bash
apt-get install -y python3-venv            # Debian/Ubuntu ship venv without ensurepip
python3 -m venv /root/opt/glances-venv
/root/opt/glances-venv/bin/pip install "glances[web]"      # the base package cannot serve -w
```

- **`glances[web]` is mandatory, not an optimisation.** Without the extra, `glances -w` exits `status=2/INVALIDARGUMENT` with `FastAPI import error: No module named 'fastapi'` in the journal — the service looks "activating" and serves nothing.
- Run it under systemd with `ExecStart=/root/opt/glances-venv/bin/glances -w --bind 127.0.0.1 -p 61208`, then `systemctl daemon-reload && systemctl enable --now glances`. A venv keeps the daemon off the system Python and makes removal one `rm -rf`.
- Verify with `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:61208/` = `200` **and** `curl -s .../api/4/mem` returning JSON with a real `percent` — a listening port alone proves nothing, and the first `/api/4/cpu` sample reads `0.0` until a second has elapsed.
- Glances has no authentication: `--bind 127.0.0.1` plus `ssh -N -L 61208:127.0.0.1:61208 root@<host>` is the whole access story. Never widen the bind to reach it from a laptop.
- State the on-disk cost when the user cares about storage (`du -sh` the venv; ~47 MB is typical) and give the removal line: `systemctl disable --now glances && rm -rf /root/opt/glances-venv /etc/systemd/system/glances.service`.

## Rules

- **Validate a key the user pastes into chat before installing it**: decode the
  base64 blob and check the field lengths (`struct.unpack(">I", ...)`, ed25519 =
  32 key bytes), then `ssh-keygen -lf` it and report the fingerprint back so the
  user can match it against their own client. Install by piping the single line
  over ssh into `cat >>` — never retype or reflow it, and dedupe on the base64
  blob, not the trailing comment.
- **Never guess, spray, or brute-force credentials, and never accept a password
  in chat.** The path is: user adds your public key. Say so plainly and stop.
- **sshd changes go in a drop-in**, `/etc/ssh/sshd_config.d/99-hardening.conf`.
  `Include` sits at the top of `sshd_config` and OpenSSH uses first-value-wins, so
  the drop-in overrides the main file — editing the main file invites silent
  override by cloud-init drop-ins.
- **`sshd -t` then `systemctl reload ssh`**; confirm with `sshd -T | grep`. Never
  ship a config you have not syntax-tested, and never close the old session until
  a new one succeeds.
- **On a Docker host, set `DEFAULT_FORWARD_POLICY="ACCEPT"` in `/etc/default/ufw`
  before enabling ufw** — the default DROP kills container networking and can cut
  the link to your own sandbox container.
- **Docker published ports bypass ufw entirely.** A firewall rule cannot protect
  `-p 9000:9000`; rebind to `-p 127.0.0.1:9000:9000` and reach it through an SSH
  tunnel (`ssh -L 9000:127.0.0.1:9000 user@host`).
- **Inventory running admin UIs before proposing new ones.** A dashboard request is
  usually satisfied by what is already listening: audit `ss -tlnp` and `docker ps`
  first, then hand over a tunnel command. Building a custom panel to duplicate an
  installed one spends the user's tokens for a worse tool with an upkeep cost.
- **State the residual risk in the final report** and offer the fix; do not call a
  box "hardened" while an admin console is world-reachable.
- When a metric contradicts expectation (e.g. `systemctl is-active ufw` says
  inactive), resolve it before reporting *and* say what the apparent discrepancy
  was — don't silently paper over it.

## Pitfalls

- **CRLF in `authorized_keys` kills a key silently.** A Windows editor appends
  `\r`; sshd then fails to parse that line. Verify with a byte check, not grep:
  `python3 -c 'print(open("/root/.ssh/authorized_keys","rb").read().count(b"\x0d"))'`
  must print `0`, and `ssh-keygen -lf <file>` must list every key you expect.
- **`AuthorizedKeysFile` can name more than one file — audit every path sshd prints.**
  `sshd -T | grep -i authorizedkeysfile` on Debian/Ubuntu answers
  `.ssh/authorized_keys .ssh/authorized_keys2`; a provider/support key parked in
  `authorized_keys2` grants root and is invisible to an `authorized_keys`-only
  audit. Fingerprint every file (`ssh-keygen -lf`) and report the total across
  files, never the count in one — then state the extra entry as a finding with its
  owner label (`root@<provider-box>` = vendor support access) instead of quietly
  folding it into the total.
- **`ssh <public-ip>` run *on the box itself* fails with `Permission denied
  (publickey)` once key-only login is in place** — expected, not broken hardening:
  the host holds no private key and password auth is off. Say that and give the
  local form (`curl http://127.0.0.1:<port>`) instead of re-enabling passwords; a
  tunnel is always opened from the client machine, never from the server.
- **`grep -c $"\r"` is not an escape test** — `$"..."` is locale translation, so it
  greps for a literal `r` and reports false positives. Use `$'\r'` or python bytes.
- **`grep -c` prints `0` and exits 1 on no matches**, so `grep -c ... || echo 0`
  emits `0` twice. Append `|| true` instead when the count may be zero.
- **`systemctl is-active ufw` returns `inactive (dead)` on a perfectly enabled
  firewall** — ufw.service is a oneshot loader. Judge it by `ufw status`
  (`Status: active`) and `iptables -L INPUT -n` (policy `DROP`), plus `is-enabled`.
- **Removing a ufw rule needs the v4 and v6 entries gone**; `ufw delete allow
  9000/tcp` may report only the v6 rule. Re-read `ufw status` to confirm.
- **Restarting fail2ban can clear its currently-banned list** even though `Total
  banned` persists. Re-read `fail2ban-client status sshd` after a restart instead of
  asserting the bans are still enforced.
- **Recreating a container to change port bindings**: rename + stop the old one,
  `docker run` the replacement against the *same named volume*, verify the data is
  intact (for Portainer, `GET /api/system/status` must return the same
  `InstanceID`), and only then `docker rm` the old container. Never `rm` first.
- **Tunnel port collisions**: `-L 9000:...` fails if local 9000 is taken — use
  `-L 19000:127.0.0.1:9000` when testing from a machine that already runs the app.
- **Quote remote shell one-liners in single quotes** and escape remote awk fields
  (`\$3`) or your local shell expands them before ssh sees them; also avoid
  `set -e` around probes you expect to fail.
- Port 22 with `PasswordAuthentication yes` on a public IP collects hundreds of
  attempts per day within hours — presence of failures is normal, the absence of a
  firewall and fail2ban is the finding.

## Verify

- [ ] Fresh key login succeeds after every change
- [ ] `ssh -o PubkeyAuthentication=no -o PreferredAuthentications=password` gives `Permission denied (publickey)`
- [ ] External probe shows only intended ports; everything else filtered
- [ ] `ufw status` active, INPUT policy DROP, fail2ban jail active with `banaction = ufw`
- [ ] Every path in `sshd -T | grep -i authorizedkeysfile` fingerprinted; the root-capable key total covers all of them
- [ ] Data-bearing containers still `Up` and answering after firewall/package changes

## References

- `references/ssh-audit-and-access.md` — outside-in recon, key onboarding, audit command batches, connect commands for macOS/Linux/Windows.
- `references/sshd-ufw-fail2ban.md` — hardening drop-in, ufw + fail2ban config, verification tests, loopback rebind + tunnel recipe.
