# Pi and Ness — additional CLI coding engines

Two engines beyond `dsh`, both installable inside the container, both OpenAI-compatible
enough to point at the same DeepSeek key. Reach for them when the coordinator wants a
*tool-loop harness* (read/edit/bash in its own context) rather than a chat completion.

Do not add either as a new team seat; they are engines under an existing seat
(CODER/WORKER/PLANNER).

## Install (container, ~20 s each)

```bash
# Pi — Node >= 22.19; npm install does not need lifecycle scripts
npm install -g --ignore-scripts @earendil-works/pi-coding-agent   # -> pi 1.6.x
# or the pinned installer: curl -fsSL https://pi.dev/install.sh | sh

# Ness — Python >= 3.12, ships `ness` CLI + Python SDK
pip3 install --quiet ness-agent                                    # -> ness 0.2.x
# or: curl -fsSL https://nessagent.dev/install.sh | sh
```

Verify with `pi --version` / `ness --version`, never with `--help` alone (help prints even
when the install is half-broken).

## Driving them non-interactively

```bash
pi --provider deepseek --model deepseek-flash --print "task"      # text out, exits
pi --mode json --provider deepseek --model deepseek-flash "task"    # JSONL events
pi --continue        # resume last session for this directory; --session-id <id> to pin one

ness --print --model deepseek-flash --base-url https://api.deepseek.com/v1 \
     --api-key "$DEEPSEEK_API_KEY" "task"
```

- Pi auth per provider from env: `DEEPSEEK_API_KEY`, `GROQ_API_KEY`, `GEMINI_API_KEY`,
  `OPENROUTER_API_KEY`, `ANTHROPIC_API_KEY`, … (`pi auth check` / `pi auth print-api-key`).
  `OPENAI_API_KEY` is *not* what a DeepSeek model reads.
- Ness has no provider table: model, base URL and key are three flags (or `MODEL_NAME`).
  It is 0.x — treat its API and config as movable.
- `ness --yolo` approves every tool call. Never on a box or repo that matters; on Ness the
  safe defaults are the ones to keep. `ness -w` runs inside an isolated git worktree.

## Wiring check that costs nothing

Export a deliberately invalid key and read the failure. The engine never gets a chance to
spend, yet the whole path (flag/env resolution → provider → endpoint → HTTP client) is
exercised:

```bash
export DEEPSEEK_API_KEY=sk-invalid-test
pi --provider deepseek --model deepseek-flash -p "say ok"
```

| What comes back | What it means |
|---|---|
| `401 … Your api key: ****test is invalid` | Wiring is correct; only the real key is missing |
| `No API key found for provider <x>` | Env var name is wrong for that provider/model pair |
| `Model "…" not found for provider "…". Using custom model id` | Model id is wrong — fix it, the 401 after it is a red herring |
| Ness: pydantic `int_parsing` / `invalid_request_error` validation dump | Request reached the provider and the provider answered with an error object — read the embedded string, not the validation noise |
| DNS/connect error | Endpoint/base URL problem, not credentials |

State in the report exactly what was proven: "reaches the provider, key absent" is honest;
"installed and working" is not when no real call ran.

## Getting the model id right

Pi ships a local provider catalog; the ids inside it are what `--model` accepts. Guessing
`deepseek-chat` gets the "custom model id" warning and an avoidable failed run.

```bash
cd /usr/local/lib/node_modules/@earendil-works/pi-coding-agent
python3 -c "import json;d=json.load(open('node_modules/@earendil-works/pi-ai/dist/providers/data/deepseek.json'));\
print([v['id'] for a in d.values() for v in a.values()])"
```

The file is nested `{ "<api-type>": { "chat:<id>": {id, name, baseUrl, cost, …} } }` — take
the inner `id` (e.g. `deepseek-flash`, `deepseek-v4-pro`), and the `cost` block is a ready
price table for quoting spend.

## Wrapper shape (mirror for any new engine)

```bash
#!/usr/bin/env bash
set -uo pipefail
ENVF=${HARNESS_ENV:-/root/.hermes/.env}
[ -f "$ENVF" ] && { set -a; . "$ENVF"; set +a; }   # set -a matters: a bare `.` does not export
PROMPT=${1:?prompt required}; cd "${2:-$PWD}" || exit 1
exec pi --provider "${PI_PROVIDER:-deepseek}" --model "${PI_MODEL:-deepseek-flash}" --print "$PROMPT"
```

Ship wrappers plus one idempotent setup script under `/shared/bin/` (host
`/root/hermes_shared/bin/`), named by what it does (`harness_setup.sh`, `pi.sh`,
`ness.sh`). The setup script must: report each engine's version, install only what is
missing, never overwrite an existing `dsh`, load `/root/.hermes/.env`, then run **one**
smoke line per engine. Make the env path overridable (`HARNESS_ENV`) so it can be tested
with a fake key file without touching the real one — and test it that way before handing it
over.

## Who runs what

Installs land in the container, but the keys live in the host `.env`. So the honest
deliverable for this user is: install + prove the path here, then one copy-paste host
command (`bash /root/hermes_shared/bin/harness_setup.sh`) whose smoke test is the real
proof. Do not claim a working engine from a container-only test, and do not ask him to
reinstall by hand what the script already does.
