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
| **Antigravity** | yes — best fit for a coding seat | Standalone IDE **and** CLI `agy` with an ACP server (`agy acp`), Python SDK `google.antigravity` (`LocalAgentConfig(api_key=GEMINI_API_KEY)`), MCP apps, custom agents as `agent.md`. Delegable the same way as `dsh`. |
| **Flow** (AI video studio) | no public API | Flow is a browser editor; Google documents no API. Programmatic video goes through **Vertex AI Veo 3.1** (billed per second) or **Gemini API Omni Flash** — Veo was removed from the Gemini API, so an old `veo` snippet is dead. Third-party services drive Flow with your own account cookies (paid, breaks easily); browser automation is the only "use Flow itself" route. |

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
