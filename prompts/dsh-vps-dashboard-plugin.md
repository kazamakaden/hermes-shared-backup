# Prompt for DeepSeek Harness — VPS realtime dashboard plugin

Paste everything between the `===` markers into `dsh tui` (or `dsh headless "…"` if you inline it).

---

===

You are working on the VPS at /root. Build a **DSH web-client plugin** named `vps-dashboard` that adds a left-sidebar entry and a realtime VPS monitoring panel, plus a small guarded action panel. Work only inside `/root/dsh-plugins/vps-dashboard`. Do not modify anything under `/usr/lib/node_modules`, and do not change existing profiles except by `dsh plugin add`.

## 1. Read the real API before writing code

Confirm these extension points in the installed packages under `/usr/lib/node_modules/@deepseek-ai/dsh/node_modules/@deepseek-ai/` before coding (read the READMEs, then the `lib/*.js` if the README is ambiguous):

- `dsh-client-ui-sidebar` — a plugin adds a panel entry by registering an icon component into the root-scoped **`sidebar.panellist`** list with `id`, optional `order`, and a string or locale-aware `label`; the panel body is registered into the layout's root-scoped **`main`** keyed slot **with the same id**. Selecting an id with no `main` registration throws.
- `dsh-client-ui-layout` — the `main` slot and `usePanelInfo` / `selectPanel` selection state.
- `dsh-api-gateway` + `dsh-api-remotes` — typed Client→Host calls (`ctx.typertGateway` host side, `ctx.remote` client side). Unary calls go over HTTP POST `/api/...`; **streams** use the `/api/remote.mux` WebSocket and are the supported realtime path. Use a stream (`@Remote({ mode: 'stream' })` returning an async iterable) for live metrics; do not add a second websocket server of your own.
- `dsh-api-remote-access` — every non-owner call passes through `ctx.remoteAccess.decide({ principal, action, resources, args })`. Declare your resources; do not bypass the check.
- `dsh-api-terminal-controller` — the supported way to run shell commands in the session's execution environment with typed Remote control. Prefer it over spawning your own child processes.
- A shipped plugin's `package.json` shows the manifest shape (`"dsh": { "client": { "inject": [...], "platform": "web" } }`). Copy that shape; reuse the `@deepseek-ai/*` versions already resolved in the profile instead of pinning new ones.

If any of the above turns out not to exist in this version (`dsh --version`, expected `0.2.2-rc.1`), stop and report which assumption failed instead of inventing an API.

## 2. What to build

**Read-only metrics first (v1).** The panel shows, refreshing at least every 2 s:

- host: uptime, load average, CPU core count, memory used/total, swap used/total, root-disk used/total, per-mount usage for the 3 busiest mounts
- containers: `docker ps` name/image/status/uptime for running containers (degrades to "docker not available", never throws)
- listening ports: distinct listening TCP ports with owning process names
- top 5 processes by RSS
- a footer line with the collection timestamp and the collection cost in ms

**Guarded actions (v2, behind a flag `--enable-actions`, default off).** An allowlist, not a shell:

| action id | effect | guard |
|---|---|---|
| `docker.restart` | restart one container by name | name must match `^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,62}$` and exist |
| `docker.logs.prune` | truncate a container log above 50 MB | size re-checked server-side immediately before truncation |
| `files.purge_tmp` | delete entries under `/root/tmp/` older than 7 days | path must resolve inside `/root/tmp/` after `realpath`, never a symlink target outside it |
| `cache.clear` | clear `/root/dsh-plugins/vps-dashboard/.cache` | never follows symlinks |

Rules for actions, non-negotiable:

1. Two-step: a `preview(action, args)` call returns a human-readable summary plus a one-time token valid 60 s; `execute(action, args, token)` refuses without that token.
2. No action takes a raw command string, a glob, or a regex from the client. Parameters are typed and validated server-side.
3. Every attempt (allowed or refused) appends one JSON line to `/root/dsh-plugins/vps-dashboard/audit.log` with timestamp, action, args, decision, reason.
4. A unit test must prove a non-allowlisted action id and a path-escape attempt are both refused.
5. Never implement database access, `rm -rf`, `docker system prune -a`, or arbitrary SQL. If asked for "phpMyAdmin-like delete", the answer is the allowlist above — say so in the README rather than widening it.

## 3. Packaging and install

- Package name `dsh-plugin-vps-dashboard`, ESM, Node 22+, TypeScript optional but if you use it commit the built `lib/`.
- Entries: host (`lib/index.js`) and client (`lib/client.js`), plus `locale/en.json` and `locale/th.json` for the sidebar label ("VPS Dashboard" / "แดชบอร์ด VPS").
- Install into the web profile: `dsh plugin --profile web add file:/root/dsh-plugins/vps-dashboard`, then `dsh web --port 3080`.
- Bind loopback only (`127.0.0.1:3080`). Put the SSH-tunnel instruction in the README: `ssh -N -L 3080:127.0.0.1:3080 root@<vps>`.

## 4. Gates — report each one honestly

Run these yourself and paste the real output. Do not claim a gate passed that you did not run:

1. `cd /root/dsh-plugins/vps-dashboard && pnpm test` — unit tests green, including the refusal tests.
2. `dsh plugin --profile web add file:/root/dsh-plugins/vps-dashboard` — exits 0 and the dependency shows in `/root/.dsh/profiles/web/package.json`.
3. `dsh web --port 3080` boots without a plugin load error; the sidebar shows the new entry. Capture the boot log lines that prove the plugin loaded.
4. Reload the page: no console error, the panel renders live numbers, and the values change between two snapshots 3 s apart.
5. `--enable-actions` off by default: `execute` returns a refusal, and `audit.log` contains that refusal.

If `dsh web` fails because `node-pty` / `koffi` / `dsh-subprocess-local` postinstall scripts were skipped at install time, run the allow-scripts reinstall printed by the earlier npm warning, then retry once — and report whether that was the cause.

## 5. Deliverable

`README.md` with: what it shows, how to install, how to run, how to uninstall, the action allowlist with its guards, the audit-log format, and a "known limits" section (single-host only, no auth beyond dsh's own browser trust fence, metrics sampled not streamed from the kernel, actions are irreversible). Then report: files created, gate results, and anything you could not make work.

===
