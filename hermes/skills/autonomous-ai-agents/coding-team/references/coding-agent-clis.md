# Harness CLIs: Pi, Ness, DeepSeek Harness (dsh)

Three agent CLIs sit under existing seats — none of them is a new seat (roster stays at 11). Role split Kamin
ordered: **plan → dsh**, **repo code → Pi**, **multi-step / batch → Ness**, with Agent Ka coordinating as
**secretary** (writes the ORDER, dispatches, reviews the diff, runs the gate, reports).

## Install (idempotent, free, no subscription)

```bash
npm install -g --ignore-scripts @earendil-works/pi-coding-agent     # Pi, needs Node >= 22.19
pip3 install ness-agent                                            # Ness, needs Python >= 3.12 (0.x API)
# dsh is already on the host from the official DeepSeek Harness installer — never install over it
```

Check first (`command -v pi ness dsh`, `--version`); re-running an installer is harmless but pointless. Both are only
useful where the API keys are: `/root/.hermes/.env` on the host, so a sandbox install proves packaging, not the
working loop.

## Wire them with thin wrappers

Put wrappers in `/shared/bin` so they look like every other `bin/*.sh`:

```bash
# bin/pi.sh — one-shot, non-interactive
[ -f "$ENVF" ] && { set -a; . "$ENVF"; set +a; }
cd "${2:-$PWD}" && exec pi --provider "${PI_PROVIDER:-deepseek}" --model "${PI_MODEL:-deepseek-flash}" --print "$1"

# bin/ness.sh — one-shot (--print), OpenAI-compatible base URL + key
exec ness --print --model "${NESS_MODEL:-deepseek-flash}" --base-url "${NESS_BASE_URL:-https://api.deepseek.com/v1}" \
  --api-key "${DEEPSEEK_API_KEY:?ไม่มี DEEPSEEK_API_KEY}" "$1"
```

- Source the env file rather than copying keys into a second config.
- Pi reads provider keys straight from the environment (`DEEPSEEK_API_KEY`, `GROQ_API_KEY`, `GEMINI_API_KEY`, …) and
  falls back to `~/.pi/auth.json` written by `/login`; for headless use the env var is the whole setup.
- Ness takes `--api-key` / `--base-url` explicitly, so any OpenAI-compatible endpoint works.
- One small file each — no config framework, no daemon.

## Model ids differ from the vendor's model names

Pi resolves models from its bundled provider catalog, so a wrong id only warns ("Model … not found for provider …
Using custom model id") and then 401s or 404s. Read the catalog instead of guessing:

```bash
cd $(npm root -g)/@earendil-works/pi-coding-agent
python3 -c "import json;d=json.load(open('node_modules/@earendil-works/pi-ai/dist/providers/data/deepseek.json'));print(list(d['openai-completions']))"
```

The DeepSeek provider's ids are `deepseek-flash` and `deepseek-v4-pro` (a bare `deepseek-chat` is *not* in the
catalog). The same file carries baseUrl, context window and per-million cost — quote those when arguing about spend.

## Verification without a real key

A 401 is success for wiring: it proves the CLI found the key, built the request and reached the vendor.

```bash
DEEPSEEK_API_KEY=sk-invalid-test pi --provider deepseek --model deepseek-flash -p "say ok"
# => 401 Authentication Fails, your api key: ****test   <- wiring correct
```

For Ness a vendor-body error also proves reachability (its pydantic parser then complains about the non-standard
error shape — that is a parser complaint, not a connection failure). Put the smoke test in the setup script so the
user runs one command where the real key lives, printing `[OK]`/`[!!]` per stage.

## Hardware reality check

A local 4B GGUF quant (~2.5 GB) plus `llama-server` does not run on a 1-core / ~2 GB RAM VPS with no GPU. When a
pipeline expects a local model, substitute the vendor API through the same OpenAI-compatible `--server` flag.

## Pitfalls

- **Pi has no sub-agents and no plan mode** — do not hand it work that needs a planner; that is dsh's job.
- **Ness is 0.x**: flags and behaviour can change between minor versions; never with `--yolo` outside a scratch repo.
- **Both edit files and run commands.** Give them a work dir, and ask for `--mode json` when the result must be parsed
  rather than scraped from prose.
- **Ship them as engines with a role, not as roster rows** — a seat means persona file, roster table, chart and
  ledger; a CLI needs none of that.
