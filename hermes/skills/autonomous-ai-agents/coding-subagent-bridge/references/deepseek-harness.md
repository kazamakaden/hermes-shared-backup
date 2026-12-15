# DeepSeek Harness (`dsh`) — install, profiles, headless use

`dsh` is DeepSeek's own coding agent, the equivalent of Claude Code/Codex for the DeepSeek API. It is the cheap engine in `coding-subagent-bridge`.

## Install

```bash
npm install -g @deepseek-ai/dsh     # package name differs from the binary: bin is `dsh`
dsh --version
dsh --help
```

Requires Node 22+. The global install lands the binary at `/usr/bin/dsh`. Not the same package as the community `deepseek-harness-cli` (npm `@peiyu_wang/deepseek-harness-cli`, bin `deepseek`/`dsh`) — check `npm view <name> version` before installing, `@deepseek-ai/dsh` is the official one.

Auth: it reads `DEEPSEEK_API_KEY` from the environment (a repo-local `.env` also works when running from a source checkout). The key already present in `~/.hermes/.env` is enough — no separate signup, and the harness logs `model listing from https://api.deepseek.com/models loaded N model(s)` on startup, which is a quick proof that auth resolved.

## Profiles

Profiles are stacks of plugin-bundle patches under `$DSH_HOME` (default `~/.dsh`):

| Command | Behaviour |
|---|---|
| `dsh headless "job"` | One task, prints the answer, exits — the scriptable mode |
| `dsh web` | Browser UI on 127.0.0.1:3080 |
| `dsh tui` | Interactive terminal UI |
| `dsh --profile sdk` | JSON-RPC stdio server for SDK clients |
| `dsh --profile acp` | ACP stdio server for automation clients |

`dsh profile list` is not a command — an unknown subcommand is parsed as a profile name and fails with `profile "..." does not exist`. Read profiles off `--help` / `$DSH_HOME/profiles`.

## Headless invocation

```bash
export DEEPSEEK_API_KEY=...            # or rely on the bridge, which injects it from ~/.hermes/.env
cd /path/to/workdir
dsh headless "task text" < /dev/null
```

- Redirect stdin from `/dev/null`; without it a run can sit waiting for input instead of exiting.
- Reasoning traces appear on stdout as `dsh: reasoning:` lines followed by the final answer — parse the tail, not the whole stream.
- There is no `-m/--model` flag on the headless profile; the model comes from the `$DSH_HOME` profile's `agent-default-model` entry. Override it per run with a `--patch` overlay — see the next section.
- It reports success through its prose answer, not an exit code that reflects test results — hence the bridge's external pass/fail signal (pytest) rather than trusting the answer.

## Switching model per run (`--patch` overlay)

`dsh` exposes no model flag: the model is a config entry. Read the composed tree for the entry and its
exact keys, then override it from the CLI.

```bash
dsh --profile headless --dump-config | grep -A4 'id: agent-default-model'
# - id: agent-default-model
#   name: '@deepseek-ai/dsh-agent-default-model'
#   config:
#     provider: deepseek-official
#     model: deepseek-flash
```

Overlay file (e.g. `/root/hermes_shared/dsh-pro.yml`):

```yaml
- id: agent-default-model
  config:
    provider: deepseek-official
    model: deepseek-v4-pro
```

```bash
dsh --profile headless --patch /root/hermes_shared/dsh-pro.yml "task text"
```

- **A patch replaces that entry's whole `config` block — it does not merge.** Omit `provider:` and the
  run dies before the first turn with `Plugin headless-runner (required) Missing services:
  agentDefaultModel`. Copy every key from `--dump-config`, not only the one you are changing.
- Prove the swap before spending on real work: `--patch … --dump-config` shows the composed entry, then
  a one-line smoke task (`Reply with exactly: PRO`) confirms the new model answers.
- `--dump-config-schema` refuses to run without `--profile <name>`; both dumps are profile-scoped.
- Keep one overlay file per model and let the router pass it (`kind: deep` → `dsh-pro`) so no caller
  hand-edits profile YAML. `deepseek-v4-pro` costs several times `deepseek-flash` per output token —
  reserve it for design/architecture/deep-review orders, not volume.

## Post-install caveat

Recent npm versions refuse install scripts unless allowlisted; the install prints a warning naming `@deepseek-ai/dsh-subprocess-local`, `koffi`, `node-pty`, `@google/genai`, `protobufjs`. Headless work runs fine without them (file edits, shell, pytest), and so does `dsh web` — verified on 0.2.2-rc.1: ~6 s to first HTTP response with no plugin-load or PTY error in the boot log. A missing native module is therefore not the first suspect when the web UI misbehaves. The prebuilt native bits matter for full terminal/PTY UIs — if `dsh tui`/`dsh web` misbehave, reinstall with:

```bash
npm install -g --allow-scripts=@deepseek-ai/dsh-subprocess-local,koffi,node-pty,@google/genai,protobufjs @deepseek-ai/dsh
```

## Cost measurement

DeepSeek exposes a balance endpoint that the bridge samples before and after each job:

```bash
curl -s -H "Authorization: Bearer $DEEPSEEK_API_KEY" https://api.deepseek.com/user/balance
# {"is_available":true,"balance_infos":[{"currency":"CNY",...},{"currency":"USD",...}]}
```

`total_balance` is decimal currency, so the delta quantises to ~0.01 — fine for a day's spend, useless for one small job. Two currencies may be listed (USD and CNY, with a `granted_balance` that is spent first); compare per currency and do not sum them.

Rate reference for the same token counts (per 1M tokens): `deepseek-flash` $0.30 in / $1.20 out at peak, half off-peak, cache hit ~$0.003. Claude Sonnet 5.5 is $2/$10, Opus 5.5 $4/$20 — i.e. dsh is roughly an order of magnitude cheaper per equivalent token.

## Web client plugin surface

`dsh web` is a plugin host, so a custom panel is an ordinary cordis plugin rather than a fork of the app. Extension points confirmed in the installed packages (`/usr/lib/node_modules/@deepseek-ai/dsh/node_modules/@deepseek-ai/`):

| Need | Package | Hook |
|---|---|---|
| Left-sidebar entry | `dsh-client-ui-sidebar` | register an icon component into the root-scoped **`sidebar.panellist`** list with `id`, optional `order`, string/locale `label`; there is also `sidebar.panellist.actions` for the overflow **More** menu |
| Panel body | `dsh-client-ui-layout` | root-scoped **`main`** keyed slot **with the same id**; `usePanelInfo` reads selection state, `selectPanel` changes it. Selecting an id with no `main` registration throws |
| Typed host calls | `dsh-api-gateway` + `dsh-api-remotes` | `ctx.typertGateway` (host) / `ctx.remote` (client); unary calls POST under `/api` |
| Realtime | `dsh-api-gateway` | a stream method (`@Remote({ mode: 'stream' })` returning an async iterable) rides the existing `/api/remote.mux` WebSocket — do not stand up a second socket server |
| Permissions | `dsh-api-remote-access` | every non-owner call runs `ctx.remoteAccess.decide({ principal, action, resources, args })`; declare resources instead of bypassing |
| Running shell | `dsh-api-terminal-controller` | typed Remote control over the session's execution environment, bounded screen buffer — prefer it to your own child processes |

Packaging and install:

```bash
dsh plugin --profile web add file:/root/dsh-plugins/<name>   # or github:<user>/<repo>, forwarded to pnpm in the profile dir
dsh web --port 3080                                            # binds 127.0.0.1; reach it over an SSH tunnel
```

- A profile is `$DSH_HOME/profiles/<name>/` with a `package.json` (`dsh.profile.bundles` plus plugin deps) and a user `cordis.patch.yml`. Profiles auto-initialize from shipped templates on first boot, so a fresh install may show only `headless` until `dsh web` runs once.
- Copy the manifest shape from a shipped plugin's `package.json` (`"dsh": { "client": { "inject": [...], "platform": "web" } }`) and reuse the `@deepseek-ai/*` versions already resolved in the profile rather than pinning new ones.
- The web UI has no login form, but it is **not** unauthenticated: at startup it prints exactly one access URL carrying `?token=…`, and a request to `/` without that token returns **401** (verified). Tell the user to open the printed URL, treat the token as a secret, and never expose the port publicly — publish the `ssh -N -L 3080:127.0.0.1:3080 root@<host>` line instead.
- Look at an existing web plugin's README before authoring: they document slot names and locale wiring concretely, and the public directory lists hundreds of examples (`dsh plugin --profile web add github:<user>/<repo>`).
