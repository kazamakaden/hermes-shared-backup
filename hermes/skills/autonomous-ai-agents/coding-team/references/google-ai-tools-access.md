# Google AI tools — what an agent can actually drive

Answer "can we automate Google tool X?" from this matrix instead of promising parity across all four.
Re-verify the two "no API" rows before refusing: Google ships changes fast, and a stale "no" is worse
than the five minutes a docs check costs. Never quote a price from memory — open the pricing page in the
same session (Kamin's rule: cheapest decisive test, never a subscription).

| Tool | Agent access | Notes |
|---|---|---|
| **Gemini API** | real, already wired | Key in host `.env` (`GEMINI_API_KEY`), free tier; `bin/research.py` calls it first in its chain. Use as the team's brain. |
| **Gems** (Gemini app custom bots) | no official API | Community `gemini-webapi` can create/manage Gems through browser cookies — breaks on UI/auth change. A per-seat system prompt reproduces the behaviour without the fragility; say so instead of offering the cookie hack. |
| **NotebookLM / "Gemini Notebook"** | partial — unofficial CLI for personal accounts | Google's *documented* REST API (`google.cloud.notebooklm.v1alpha` / Discovery Engine) is the **business/enterprise** edition only: GCP project, IAM, per-licence (~$9/licence/month, **min 15 licences**), and it covers notebooks + sources, not chat. Blog posts claiming an official free "Gemini Notebook API" for personal accounts exist and are not backed by Google's docs — check `docs.cloud.google.com` before promising it. Personal accounts are driven by the unofficial `notebooklm-py` CLI: host-side `bin/nlm.sh` → `/root/.local/venvs/nlm/bin/notebooklm`, cookie auth at `/root/.notebooklm/profiles/default/storage_state.json`. |
| **Antigravity** | yes — best fit for a coding seat | Four surfaces on one harness: App 2.0 (desktop agent manager, the default/most-used surface), Antigravity IDE (VS Code fork), CLI `agy` (terminals/SSH/headless/CI), Python SDK `google.antigravity`. Only `agy` is reachable from the VPS — the App/IDE live on the owner's PC. `agy acp` = ACP server, MCP apps, custom agents as `agent.md`. Delegable the same way as `dsh`. |
| **Flow** (AI video studio) | no public API | Flow is a browser editor; Google documents no API. Programmatic video goes through **Vertex AI Veo 3.1** (billed per second) or **Gemini API Omni Flash** — Veo was removed from the Gemini API, so an old `veo` snippet is dead. Third-party services drive Flow with your own account cookies (paid, breaks easily); browser automation is the only "use Flow itself" route. |

## Antigravity CLI (`agy`) on the host — install, auth, headless

1. Install: `curl -fsSL https://antigravity.google/cli/install.sh -o /tmp/agy_install.sh && bash /tmp/agy_install.sh`
   → flat binary at `~/.local/bin/agy`; the installer prints a PATH warning, prepend `$HOME/.local/bin` in every ssh command that calls it (`agy` is not in the non-login PATH).
2. Auth — pick by what the key can do, do NOT assume the API-key route works:
   - API-key route: `~/.gemini/antigravity-cli/settings.json` = `{"modelProvider": "gemini"}` + `GEMINI_API_KEY` exported. Then check the model list: `agy -p "/model"`.
   - On the team's **free-tier** key that list is only `gemini-3.1-pro-low` and every run dies with `429 limit: 0 … gemini-3.1-pro`; `--model gemini-3.5-flash` / `gemini-flash-latest` are rejected as "not a known model", so there is no cheaper model to switch to. A signed-in account sees the whole list (e.g. "Gemini 4 Neon (High)").
   - When the key route is quota-0, use the account instead: `agy login --no-browser` prints a URL for the owner to approve (headless/SSH), `agy login --status` exits 0 when signed in. `-p` print mode uses the cached credentials, so sign in once before scripting.
3. Headless calls: `agy -p "<prompt>" [--output-format json|stream-json] [--mode plan|auto|accept-edits] [--print-timeout 10m]`. Default is the TUI; `-p` is the only form usable from a script/ORDER.
4. Never print the key: source it in the same ssh shell (`set -a; . /root/.hermes/.env; set +a`) rather than echoing it.

## Ordering the work

1. Wire the tools with a real API first (Gemini → Antigravity), because they cost nothing in maintenance.
2. NotebookLM stays a **reader of digests we wrote**, not a search engine — the research rule is
   web ≥3 sources → import → report citing both sides (`bin/nlm_import.sh`, `bin/research.py`).
   Its cookie session dies silently: run `nlm list` before wiring anything, and when the owner refuses to
   export cookies, log in through a browser on the host instead
   (`secret-handling` → `references/headless-browser-login.md`).
3. Anything with no API (Gems, Flow) runs as a human step; put the manual step in the ORDER's DONE
   line rather than implying the agent does it.
4. Video generation is the one line item that scales in money, not time: name the per-second price
   before generating anything, or leave it closed.
