# Gemini CLI as a second engine

Google's CLI coding agent, free to run, useful as the cheap-but-strong engine that is neither `dsh`
nor Claude Code. Verify the flags against `gemini --help` on the box before quoting them to a user —
they change between releases.

## Install and authorise

```bash
node -v                      # needs >= 20
npm install -g @google/gemini-cli
gemini --version
```

Two auth paths, with materially different quotas:

- **Google account login** (`gemini`, interactive, browser): ~1,000 model requests/user/day. Needs a
  desktop browser — awkward on a headless VPS, so not the default there.
- **API key** (`GEMINI_API_KEY`, from AI Studio): ~250 requests/day, Flash-class models only. Works
  headless, which is what a server needs; the quota is the price of skipping the login.

Free-tier caveat to state out loud before the user pastes anything: **free-tier prompts and outputs may
be used to improve Google's products.** Never route secrets, customer data or `.env` contents through a
free-tier key; paid tier is the only place for that.

## Headless invocation

```bash
timeout 900 gemini -p "$(cat "$ORDER")" --output-format json
```

- `-p/--prompt` (or any non-TTY run) switches it into headless mode: one answer, no TUI.
- `--output-format json` returns `{response, stats, error}`; `stream-json` gives newline-delimited
  `init` / `message` / `tool_use` / `tool_result` / `result` events instead.
- Model choice is a `-m/--model` flag; confirm the current model id on the box rather than assuming
  the marketing name is the API id.

Exit codes to script against: `0` success, `1` general/API failure, `42` invalid prompt or args,
`53` **turn limit exceeded**. Treat 53 as "task too big", not "engine broken" — split the order.

## Where it fits in the routing

- `kind: code` orders — writing, refactoring, test-driven fixes — when the budget is near zero and the
  free quota has room.
- Long batch runs (hundreds of files, repeated sweeps) belong on the paid-per-token engine instead:
  a free daily request cap kills a batch halfway and the rerun is not free either.
- Anything containing secrets stays on the paid engine for the training-data reason above.

## Headless trust gate and auth check

A non-TTY run refuses to start until the workspace is trusted:

    Gemini CLI is not running in a trusted directory...

Pass `--skip-trust` or export `GEMINI_CLI_TRUST_WORKSPACE=true` in the wrapper once, instead of
re-diagnosing it per job. With no credential at all, the headless JSON carries `"code": 41` and
*"Please set an Auth method ... GEMINI_API_KEY, GOOGLE_GENAI_USE_VERTEXAI, GOOGLE_GENAI_USE_GCA"* —
that is a missing key, not a bad model id.

## When the CLI path stalls: drive the REST endpoint instead

Symptoms: headless runs die with `status: 503`, `fetch failed`, or hang until the timeout, while a
plain `curl` to the same API answers in under a second. The CLI streams and retries with backoff, so
one flaky hop becomes minutes of waiting. Do not keep retrying the CLI — swap the transport:

    K=$(grep '^GEMINI_API_KEY=' /root/.hermes/.env | cut -d= -f2-)
    curl -sS --max-time 60 -H "x-goog-api-key: $K" -H 'Content-Type: application/json' \
      -d '{"contents":[{"parts":[{"text":"Reply with exactly: OK"}]}]}' \
      "https://generativelanguage.googleapis.com/v1beta/models/<model>:generateContent"

Wrap that call once (`bin/gemini.py text|image "<prompt>" [model] [outfile]`) and point the router's
gemini engine at the wrapper; every later order then uses the working transport. Two mechanics to keep:
shell out to `curl` from Python rather than `urllib` (the sandbox urllib hangs on the IPv6 handshake),
and probe with a 30-60 s `--max-time` so a dead hop costs seconds, not a quarter of an hour.

`GET /v1beta/models` with the same header is the cheap key-works check and the authoritative list of
model ids on that account.

## Image and TTS models are usually outside the free tier

`gemini-*-image`, `nano-banana-*` and similar answer `429 ... free_tier_requests, limit: 0` on a free
API key — generation is billed. So "Gemini can make pictures too, right?" is answerable only after
probing that exact model (`:generateContent` plus `generationConfig.responseModalities: ["IMAGE"]`).
Text models on the same key answer normally: free access is per model AND per modality. Probe one image
model before promising pictures, and say plainly that enabling billing is the only path.

## Pitfalls

- **Free quota is per user per day and resets on Pacific time**, so a Thai/SEA evening can already be
  inside the next reset window. Say the reset hour in local time when the user is budgeting runs.
- **The CLI does not commit, and should not.** Run it in a dedicated `git worktree` per task so two
  engines never edit the same tree, and let the coordinator review the diff.
- **`command -v gemini` failing is not a reason to fail the job** — that is exactly what the router's
  fallback to `dsh` is for. Only `NO_FALLBACK=1` should surface it as an error.
- **Two failed probes on one engine means change the layer, not retry.** A handful of 120-second CLI
  retries is experienced as a hung agent ("why it take so long", "stop"). Cap every probe at 30-60 s,
  and on the second failure switch transport (REST) or engine and say which leg failed.
- **A key pasted into a group chat is already public.** Store it in the env file and tell the user
  once, plainly, to rotate it — then carry on. Repeating the warning is nagging.
- **Check the budget of the free tier before the user plans a month on it**: quotable numbers are
  per-day requests, and the reset hour in local time is what they actually budget against.
