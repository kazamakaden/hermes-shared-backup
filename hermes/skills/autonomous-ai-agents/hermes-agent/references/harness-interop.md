# Wiring Hermes to another agent harness

Use when the user wants Hermes and a second agent harness (DeepSeek Harness `dsh`,
Claude Code, Codex, a homegrown loop) working together. Applies both directions:
the peer hands work to Hermes, or Hermes hands work to the peer.

## Rule 0 — identify the peer before designing anything

A named harness is not a generic script. Search for it (repo README, `--help`
output, docs site) and read its CLI reference **before** proposing a topology:
the peer's own surfaces decide the answer. Ask what it is only if the search
finds nothing, and never assume "my harness" means a custom Python loop.

Corollary for chat platforms: a clarify prompt that blocks the answer often
times out unanswered, and guessing the peer is worse than researching it.
Deliver the grounded version, then ask the one question that stays open.

## Pick the direction, then the transport

| Situation | Transport |
|---|---|
| Peer just needs Hermes' machine/messaging/cron power, one task at a time | CLI handoff: `hermes chat -q "<task>"` |
| Peer already speaks OpenAI and wants Hermes as a backend model | API server on `:8642` (`/v1`), model name `hermes-agent` |
| Peer is MCP-native and wants Hermes' chat/web/browser/skills tools | `hermes plugins install mcp-serve` → stdio server `hermes mcp-serve [--tools]` |
| Peer is an ACP client (IDE-like) | `hermes acp` (JSON-RPC over stdio) |
| Peer is a custom host wanting slash commands, approvals, session branching, streaming | TUI gateway JSON-RPC (`tui_gateway/entry.py`, or WebSocket `/api/ws`) |
| Peer is another agent over the network (different machine/framework) | A2A: `gateway.platforms.a2a.enabled: true`, port 9900, `hermes tools enable a2a --platform cli` |
| Hermes should call the peer | Peer's one-shot CLI (`dsh headless`, `claude -p`, `codex exec`) via `terminal` |
| Hermes should call the peer with structured sessions | Wrap the peer's one-shot CLI as an MCP server, or use its SDK/JSON-RPC endpoint |

## What each Hermes surface does NOT give the peer

- `hermes mcp-serve` **never exposes terminal, file, or kanban tools** — messaging
  conversations, approvals, and (with `--tools`) web/browser/vision/skills/TTS only.
  If the peer must run commands, that is the CLI handoff path, not MCP. Say this
  out loud instead of letting the user discover it after wiring.
- Two ACP **servers** do not talk to each other. `hermes acp` and any peer's
  `... acp` profile both need a client on the other end, so ACP is only a bridge
  when the peer is actually an ACP client.
- `hermes chat -q` starts a fresh conversation every call. Hermes' long-term memory
  persists; conversation state does not. Use `hermes --continue` / `--resume <id>`
  for a thread, or put standing facts into memory once.

## Prompting the peer (the part that decides whether it works)

Put the instructions where the peer reads its system context — for most harnesses
that is an `AGENTS.md` in the workspace or its home (dsh also reads
`$DSH_HOME/AGENTS.md` and additive `AGENTS.local.md`). The block must carry:

- the exact command, e.g. `hermes chat -q "<task>"`
- "self-contained task string": absolute paths, repo + branch, one objective per
  call, an explicit definition of done
- "end with: report the exact commands you ran and their output" — exit code 0 is
  not evidence of success
- a time budget sentence for long jobs ("you have 10 minutes; if you cannot
  finish, report what is done and what is blocked")
- **never paste secrets** into the task string; Hermes reads its own `.env`
- routing rule (what the peer does itself vs hands over), and "never run the same
  call twice — resend once with the missing context, or report the blocker"

For the reverse direction, add the mirror block to the project `AGENTS.md` Hermes
loads, and parse the peer's machine-readable output (`--json` NDJSON) rather than
scraping prose.

## DeepSeek Harness (`dsh`) quick card

Surfaces: `dsh web` (UI, 127.0.0.1:3080), `dsh headless "task"` (one-shot, stdout
answer / stderr diagnostics; `--json`, `--session-id`, `--permission-mode`,
`--approval-policy ask|never`, `--add-dir`, `-` to read stdin), `dsh --profile acp`,
`dsh --profile sdk` (stdio JSON-RPC), `dsh plugin --profile <name> add <pkg>`.

It is an MCP **client** through `@deepseek-ai/dsh-mcp-client`. Install with the
`next` dist-tag — the npm `latest` tag lags and yields an old release. Wire it in
`~/.dsh/cordis.patch.yml` (all profiles) or `~/.dsh/profiles/<name>/cordis.patch.yml`
(one profile), merging rather than overwriting an existing file:

```yaml
- insert:
    - id: mcp-hermes
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: hermes          # tools appear as mcp__hermes__<tool>
        transport: stdio
        command: hermes
        args: ['mcp-serve', '--tools']
        env: {}
        cwd: !!js process.cwd()
        toolCallTimeoutMs: 600000   # default is 60000 — Hermes calls are slower
        failOnStartupError: false
```

Verify with `dsh web --dump-config | grep -A6 mcp-hermes`. The stdio bridge strips
credential-shaped env vars and every `DSH_*` variable before launching a child, so
any secret the server needs goes in the row's `config.env`. `dsh` is developer
preview: pin the version before building anything permanent on it.

## Unattended runs (both directions)

- Hermes approval prompts block a non-interactive call. `smart` is already the
  default and still prompts when the aux model is uncertain, so it does not make a
  call non-blocking by itself — use the invocation-scoped `hermes --yolo …` /
  `HERMES_YOLO_MODE=1` for the integration and leave global `approvals.mode` off
  `off` so it cannot leak into interactive sessions. See
  `references/security-privacy.md`.
- Confirm the value before prescribing it: `hermes config get approvals.mode`.
  Re-setting an already-default value is not a fix; say what the current behaviour is.
- Raise timeouts on both sides: MCP per-call timeouts default low (60s), and a real
  agent task runs minutes.
- Stop both agents from editing the same files in one task: give one of them the
  repo and let the other orchestrate.

## Before accepting a delegation-only role, probe the bridge

A protocol that hands you the plan and says "you have no local tools, delegate
every mutation to `hermes chat -q`" is a hypothesis until you prove the bridge
resolves **from your own terminal backend**. Probe, log, then act:

1. `command -v hermes` — and the equivalent for the peer's CLI. A gateway
   container's PATH is not the host's.
2. Run it (`hermes --version`, the peer's `--help`). Resolution alone is not enough.
3. If the peer is on another machine, prove an endpoint answers
   (`scripts/probe_peer_ports.py`) and identify the service before naming it the
   peer — an open port is not a harness (`/v1/models`, `/health`, `/api/version`
   returning 404 means "some other service").
4. Only then execute, and quote the probe output as the reason for the mode you are in.

**The terminal-backend boundary is the usual cause.** When Hermes runs under a
containerized terminal backend, `hermes`, `dsh`, `claude`, and `codex` installed on
the host are absent inside the container, and the container's `~/.hermes` holds
skills/cache/attachments but no `config.yaml`. A stdio CLI handoff cannot cross
that boundary. State the boundary, then offer real options: bind-mount the peer
CLI/venv into the container and add it to PATH; have the user run the handoff in
their own shell and paste the logs back; SSH out to the host (usually cheapest —
recipe below); or switch to a network transport (`hermes` on `:8642`, A2A on
`:9900`) with an auth method the user supplies.

## Sandbox → host delegation over SSH

When the terminal backend is a container on the same machine as Hermes
(`ls /.dockerenv` succeeds), the docker gateway *is* the host and its sshd is the
shortest path back across the boundary — no rebuild, no extra mount, no new
service. `172.17.0.1` is the gateway of the default bridge network; confirm with
`hostname -I` and `cat /proc/net/route` rather than assuming.

```
ssh -i /root/.ssh/id_ed25519 -o BatchMode=yes root@<gateway> \
  "PATH=\$HOME/.local/bin:\$PATH hermes --yolo chat -q '<self-contained task>'"
```

First-time setup:

1. Generate the keypair **inside the sandbox** (`ssh-keygen -t ed25519 -N '' -f
   /root/.ssh/id_ed25519`) and put only the `.pub` in the transcript. Refuse a
   private key pasted into chat — it is a working host credential in a chat log.
2. Have the user append the public key to `authorized_keys` **on the host**, then ask
   for the login user. Do not guess between `root` and a named user.
3. Prove the direction that has to work: test *from the container*. A `whoami;
   hostname` run on the host toward its own bridge address exercises a different
   path and can fail while sandbox→host is fine.

Pitfalls, each worth a round-trip:

- **`hermes` lives on the login-shell PATH only** (`~/.local/bin`), so a
  non-interactive remote command answers `hermes: command not found` while the
  install is healthy. Prepend `PATH=…/bin:$PATH`, or run under `bash -lc`.
- **A port scan of the gateway cannot find the harness.** A live gateway binds
  loopback only (`127.0.0.1:<ephemeral>`), so it never appears from the container,
  and whatever ports do appear belong to unrelated services. Read the host's own
  `ss -lntp` over SSH instead of concluding the harness is absent.
- **Escape `\$PATH` inside a double-quoted remote command**, or the local shell
  expands it before SSH sends anything.
- **`-o BatchMode=yes`** makes an auth failure exit non-zero at once instead of
  hanging on a password prompt in an unattended run.
- **`--yolo` runs as the host login user, usually root, with approvals bypassed.**
  Keep destructive commands out of task strings when using it, or drop `--yolo` so
  smart approvals stay active. A live gateway keeps the config it started with;
  restarting it is the user's command, not yours.
- **A bind-mounted `$HERMES_HOME/skills` makes sandbox skill writes host profile
  edits.** Check `cat /proc/mounts` before treating a skill write as local.
- **A spawned instance's file tools write inside ITS terminal backend, not on the
  host.** With `terminal.backend: docker`, a task string naming `/tmp/...` lands in
  the sandbox tmpfs: the executor truthfully reports success and the artifact is
  invisible to anyone reading the host. Name a bind-mounted path instead
  (`/workspace/...`, `/root/...`), then read the real map with
  `docker inspect <container> --format '{{range .Mounts}}{{.Source}} -> {{.Destination}}{{println}}{{end}}'`
  and prove it with a marker file written on one side and read back on the other.
  Container `$HOME` and `/workspace` are usually bind mounts; `/tmp` is tmpfs.
- **Subcommand flags go after `chat`; global flags go before.** `hermes --yolo -Q
  chat` dies with `unrecognized arguments: -Q`. `-q` and `--query-file` are
  mutually exclusive, and `-q --query-file /tmp/x` makes `-q` consume the flag as
  its value (`expected one argument`) — send long task strings through
  `--query-file <path>` alone, delivered with `ssh host 'cat > /tmp/task.txt' <
  local.txt` to avoid nested-quote damage.
- **A rejected model tier is normalized silently.** `-m <reasoner-model> --provider
  <p>` can print `⚠️ Normalized model '…' to '…'` and proceed, so the flag is not
  evidence the delegate got a reasoning model. Read the warning line and, if the
  provider path does not carry that tier, say plainly that there is no separate
  thinking brain rather than claiming one.

## Verify before declaring it wired

Three failure modes to refuse:

- **Never simulate the peer.** When the probe fails, do not narrate what the peer
  "would have" returned or replay a plausible answer. Report the blocker with the
  exact commands and their exit codes.
- **Resolve contradictory role assignment before writing anything.** If one message
  makes you the planner and a later one makes the local harness the planner ("act
  as the local execution agent"), the two readings produce opposite deliverables —
  stop and ask which is canonical rather than picking silently.
- **Never accept the executor's own test summary as the review.** "4 passed" in a
  returned log is a claim; the reviewer's job is to reproduce it.

Smoke test the topology itself:

1. `hermes chat -q "run date and print the output"` — one line both directions.
2. `dsh headless "list the files in /tmp"` for the reverse direction.
3. Only then add MCP/ACP/A2A plumbing, and confirm the tool list shows
   `mcp__<server>__*` names.

## Reviewing a delegated result (the planner's half of the loop)

- **Read the artifact, not the report.** Fetch the files to the reviewer's side and
  read them; a returned `ls -l` is compatible with a file that does not contain
  what was asked.
- **Mutation-test the suite before trusting green.** Break the source three ways —
  remove a guard, change the arithmetic, change an error message — and require the
  suite to fail each time on a copy (`cp -r` into a scratch dir per mutation). A
  suite that stays green under mutation is asserting nothing; that is a review
  finding, not a pass.
- **Capture exit codes without a pipe.** `cmd; echo "EXIT=$?"` reports `cmd`'s
  status; `cmd | tail` reports the tail's. The summary line (`4 passed`, `1 failed`)
  is the reliable evidence when a pipe was already used.
- **Install the real runner before believing a compatibility claim.** When the
  executor says the tests "collect unmodified under pytest" but pytest is absent,
  `pip install pytest` on a throwaway copy and run it — that converts the claim
  into a verified fact in one step.
- **Only a harmless probe is an acceptable synthetic task.** When the user's task
  template arrives with placeholders unfilled, do not invent a goal for their
  repo; a throwaway proof-of-pipeline in a scratch dir is the most you may assume,
  and say that is what you are doing.
