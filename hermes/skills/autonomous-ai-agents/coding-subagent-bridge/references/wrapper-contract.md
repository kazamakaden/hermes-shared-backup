# hermes-coder wrapper contract (verified against the live host, 2026-11)

The wrapper is a bash script on the VPS host at `/usr/local/bin/hermes-coder`
(authoring copy inside the container: `/root/hermes-coder`). It is the only
supported entry point for delegation; never call `dsh` or `claude` directly.

## Environment facts this contract depends on

| Fact | Verified value |
|---|---|
| `dsh` in the container | absent (`command -v dsh` fails) |
| `dsh` on the host | `/usr/bin/dsh` → `/usr/lib/node_modules/@deepseek-ai/dsh/lib/bin.js`, v0.2.2-rc.1, 919M module |
| `claude` on the host | absent - `--engine claude` exits 3 |
| container → host SSH | `root@172.17.0.1:22` reachable, key `/root/.ssh/id_ed25519` |
| `/shared` | container `/shared` = host `/root/hermes_shared` (ext4, rw) |
| `/tmp` | tmpfs; invisible to the host, rejected by `run_dsh.py` |
| `/root/.hermes/skills` | read-only mount inside the container; skills change only via the skill tool |
| container node | v26.11.1 (present, but dsh's module tree is not) |

## Flags

```
hermes-coder --dir WORKDIR [options] "task text"
  --engine dsh|claude    default dsh
  --dir DIR              required; must exist ON THE HOST
  --timeout SEC          hard wall-clock cap, default 900 (timeout --kill-after=30)
  --label NAME           log filename tag, default task
  --allowed "Read,Edit"  claude only
  --max-budget USD       claude only
```

The task text is collected from all remaining positional args, so quoting is the
caller's job. `run_dsh.py` quotes every token with `shlex.quote` before the hop.

Engine invocations behind the flags: `dsh headless "<task>"` with cwd set to
`--dir`; claude uses `claude -p "<task>" --output-format json --max-turns 25`.
API key is read from `/root/.hermes/.env` on the host when not already exported.

## Output contract

One line of JSON on stdout, and two files under `/root/hermes_shared/coder-logs/`
(container `/shared/coder-logs/`): `<ts>-<label>.out.json` (raw engine output) and
`<ts>-<label>.summary.json` (the JSON below).

```json
{
  "ok": true,
  "engine": "dsh",
  "exit_code": 0,
  "label": "bench2-c",
  "dir": "/root/hermes_shared/bench2/c_feature",
  "duration_sec": 35,
  "timeout_sec": 600,
  "spend_usd": 0.0,
  "spend_cny": 0.0,
  "dirty_before": "",
  "log": "/root/hermes_shared/coder-logs/20261112T142917Z-bench2-c.out.json",
  "output_tail": "..."
}
```

Field meanings and how to read them:

- `ok` - the wrapper's *engine exit* == 0. Not proof of correct work.
- `dirty_before` - `git status --porcelain` in `--dir` before the run, first 5 entries joined by `;`.
  Non-empty means you cannot attribute later diffs to the engine: commit or stash first.
- `spend_usd` / `spend_cny` - DeepSeek balance delta around the run. Resolution is ~$0.01, so a
  tiny job legitimately reports `0.0`. Never present this as a per-token meter.
- `duration_sec` vs `timeout_sec` - hitting the cap shows `exit_code` 124 (or 137 after SIGKILL).
- `output_tail` - last 2000 chars of engine output; the full transcript is at `log`.
- `dir` - host path. Map back to the container by swapping `/root/hermes_shared` → `/shared`.

Wrapper exit codes: `0` engine ok, engine's own code when non-zero (`124` timeout,
`137` killed), `2` usage/`--dir` missing on host, `3` engine unavailable
(`claude` absent, missing API key).

## Failure modes and what they mean

| Symptom | Cause | Action |
|---|---|---|
| `{"ok":false,"error":"dir not found: ..."}` exit 2 | the host cannot see `--dir`; you passed a container-only path | use `/shared/...`, mapped to `/root/hermes_shared/...` |
| ssh exit 255 | host unreachable / key rejected | check `/root/.ssh/id_ed25519`, `BatchMode=yes` |
| no JSON on stdout | wrapper crashed before its summary | read the raw `.out.json` under `/shared/coder-logs/` |
| `claude CLI not installed` exit 3 | `claude` is not on the host | use `--engine dsh` |

## Verification marker

`/shared/coder-logs/<ts>-<label>.verified.json` is written only when the coordinator
to re-ran the signals itself:

```json
{"label": "bench2-c", "note": "coordinator re-ran pytest + structural gate: green", "at": "2026-11-12T14:30:05Z"}
```

A summary with `ok=true` and no sibling `.verified.json` is an **unverified claim** and
`scripts/coder-digest.py` reports it as such. Never let `ok=true` substitute for your own run.
