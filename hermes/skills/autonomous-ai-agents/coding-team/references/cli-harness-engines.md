# CLI coding-agent harnesses on the VPS

Three harnesses sit under the same dispatch rules. Seat counts do not change: these are **engines borrowed by
existing seats**, never new seats.

| Tool | Install | Needs | Borrowed by |
|---|---|---|---|
| `dsh` (DeepSeek Harness) | already on host (`/usr/bin/dsh`) | host `.env` | planning / architecture / deep review |
| `pi` (Pi) | `npm install -g --ignore-scripts @earendil-works/pi-coding-agent` | Node ≥22.19, `DEEPSEEK_API_KEY` (or other provider var) | repo editing: read/edit/run tests in place |
| `ness` (Ness, `ness-agent`) | `pip3 install ness-agent` | Python ≥3.12, OpenAI-compatible key + base URL | multi-step plan→act, git worktree per task, batch |

Role split when the user asks who does what: plan → dsh, code → Pi, many-step/batch → Ness, short question → the
coordinator answers alone. Adding a harness is not a reason to grow the roster.

## Wiring

Both wrappers source the host env file and run non-interactive:

```bash
# bin/pi.sh "job" [dir]
set -a; . /root/.hermes/.env; set +a
exec pi --provider ${PI_PROVIDER:-deepseek} --model ${PI_MODEL:-deepseek-flash} --print "$PROMPT"

# bin/ness.sh "job" [dir]
set -a; . /root/.hermes/.env; set +a
exec ness --print --model ${NESS_MODEL:-deepseek-flash} \
  --base-url ${NESS_BASE_URL:-https://api.deepseek.com/v1} \
  --api-key "$DEEPSEEK_API_KEY" "$PROMPT"
```

Pi reads keys from env (`DEEPSEEK_API_KEY`, `GROQ_API_KEY`, `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, …), so it needs no
`auth.json`: exporting the existing host env is enough. Ness takes `--api-key`/`--base-url` explicitly.

## Model ids come from the installed catalog, not from habit

Pi ships a provider catalog under
`$(npm root -g)/@earendil-works/pi-coding-agent/node_modules/@earendil-works/pi-ai/dist/providers/data/`.
Read the provider JSON and use an id it lists (e.g. `deepseek-flash`, `deepseek-v4-pro`); a guessed id still runs but
prints `Model "…" not found for provider … Using custom model id`, which means the price/context metadata is gone.

```bash
python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print([m['id'] for v in d.values() for m in v.values()])" \
  "$(npm root -g)"/@earendil-works/pi-coding-agent/node_modules/@earendil-works/pi-ai/dist/providers/data/deepseek.json
```

## Verify wiring without spending a real key

No `.env` in the sandbox and no budget to burn on a smoke test: export a deliberately invalid key. A reply of
`401 …Authentication Fails` (pi) or a parsed provider error (ness) proves the request reached the real endpoint with
the env key attached — that is the whole wiring check. Only the final one-line answer needs the host.

```bash
DEEPSEEK_API_KEY=sk-invalid-test pi --provider deepseek --model deepseek-flash -p "say ok" 2>&1 | tail -2
```

Ship an idempotent host script (`bin/harness_setup.sh`) that detects existing installs, installs what is missing, never
overwrites `dsh`, sources `.env`, then runs one short request per tool; make the env file path overridable
(`HARNESS_ENV`) so the same script can be exercised from the sandbox.

## Pitfalls

- **Ness surfaces auth failures as pydantic validation noise** (`body.error.code … int_parsing`). Read it as "provider
  returned an error object", not as a Ness bug; grep the tail for ok/401 instead of trusting the traceback shape.
- **Never pass `--yolo` on work touching system files.** Both harnesses can edit and execute; scope them to a repo
  worktree and keep the coordinator reviewing diffs.
- **Pi has no sub-agents or plan mode built in.** Multi-step orchestration belongs to Ness (worktrees) or the
  coordinator's ORDER sequence; asking Pi to plan gives you a single-shot edit.
- **`ness` is 0.x** — treat its flag/API surface as moving; pin nothing, re-check `ness --help` after upgrades.
- **Install location matters for keys, not for capability.** Sandbox installs are fine for probing; anything that needs
  the real key (`.env`) must run on the host.
