---
name: coding-team
description: "Kamin's VPS agent team: roster, engines, dispatch."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [orchestration, coding-agents, gemini, deepseek, dsh, workflow, team]
    related_skills: [coding-subagent-bridge, daily-time-budget-planning, hermes-agent]
---

## When to Use

Code/build work on Kamin's VPS: seat split in `references/seat-split-policy.md`; retiring/purging a seat in `references/seat-lifecycle.md`. Load before touching `bin/*.sh` under `/root/hermes_shared`.

Touching any script the host executor runs (patch + manifest hash, sandbox-vs-host paths, post-edit smoke test):
`references/host-exec-manifest-and-patches.md`.
Merging two sub-teams into one answer (coding + research through a coordinator seat, `bin/collab.py`):
`references/cross-team-merge.md`.
Turning the stack itself into a loadable manual (one builder → JSON + YAML, round-trip validated):
`references/system-manual.md`.
Scoring our own output objectively instead of on prose (code asserts, agentic write→run→verify chain,
front-end browser checks, Thai depth rubric): `references/objective-output-scoring.md`.
Keeping the roster, its counts and the team image in sync when a seat is added, retired or removed:
`references/team-roster-sync.md`.
Answering "us vs <model>, good and con, what can each not do" or "write the team, who do we have" (measured
comparison tables, not-measured cells, one-source roster/chart artifacts, chat message size limits):
`references/comparison-and-status-reports.md`.
Research that must find its own sources (search-first pipeline, measured costs, number-fabrication gates):
`references/research-pipeline-search-first.md`. Generating the team roster doc and the seat diagram image from one data source
(`bin/team_chart.py` → `TEAM_INFO.md` + `out/team.html` + PNG): `references/team-doc-generation.md`.
Engine choice, the 70/80 quota ladder, dead-engine marking and the 60/40 heavy-vs-boring tier split
(`bin/tier_route.py`, `bin/mark_dead.py`, `bin/quota_guard.py`, model choice via `growth/quota/model.txt`):
`references/team-upgrade-measurement.md` · routing table and share guard: `engine-failover` →
the `engine-failover` skill's `references/tier-routing.md`.
Two squads that work in parallel hand their outputs to one coordinating engine (`bin/collab.py --q … --code …
--research …`): the merge brief must name both sides, force it to state whether they conflict and who is right, list
what is still missing, and end with `NEXT:` three actions — and it must forbid numbers neither side supplied. Retry the
merge once on a `BRIDGE-ERR` before reporting it as failed.

**Mode rule (his words, standing).** Ordinary conversation is solo — answer directly, no squad, no ORDER, no engine
call. Only an explicit `call team` / `team research` / `team coding` starts the squad, and then the deliverable is an
artifact: an ORDER that clears `bin/preflight.py`, a gated output file, a ledger row and the numbers behind them. A
chat-only reply to "call team" is a failed run, and if the request is broad, pick one measurable piece and do it
rather than asking which one.

## TEAM RESEARCH (second squad)

| Name | Role | Engine |
|---|---|---|
| PLANNER | frames questions, searches the web, curates sources | Hermes `web_search` + `web_extract` |
| RESEARCHER | writes the cited Thai report from a digest | `bin/research.py` → `gemini` → `groq` → `cf` (in-process failover) |
| DEEP-RESEARCH | autonomous cited research | Google's agent is paid-only on this key (`limit: 0`); the seat runs on free third-party research APIs — `bin/deep_research.py`: **keyless public MCP first** (Parallel MCP 0.77–0.93 s / 10 sources, Exa MCP 0.39–0.40 s / 6 sources — no key, no signup, JSON-RPC over HTTP), then **Exa `deep-lite`** (2.09 s, 10 sources, $0.012/query — the default `type` now, since plain `deep` costs 3.4–15.8 s for the same ten results), **Tavily/Firecrawl/Serper** as the search layer; **fired: Linkup · You.com** (a one-time or expiring credit is a paid tier with a delay, and `route.sh` failover
would spend quietly) · **Valyu, Parallel paid Task API, Jina, Bright Data** (>60 s rule) · **Zhipu** (`401` on both
hosts), **Mistral** (billing-gated), **self-hosted frameworks** (two rounds, their own parser dies) — per-engine
numbers and trial protocol: `references/deep-research-seat.md`. Live chain: `parallel_mcp → exa_mcp → exa` (deep-lite). Candidate table, verified request shapes, the two-round budget for a self-host trial and the trial protocol: `references/deep-research-seat.md` |

Trigger word `team research` (same rules as `team coding`: only dispatch for real work, not for questions
about the team). A coding order may carry `need_data: <question>`; the PLANNER then researches first and
attaches `data/<slug>.md` for CODER to read — CODER must never invent an API or spec it was not given.
TEAM RESEARCH must say "ไม่พบข้อมูล" rather than fill gaps.

Flow: digest `data/<slug>.md` + brief `data/<slug>.brief.md` →
`bin/research.py <brief> <digest> research/<slug>.report.md`.
For a deep-research job there is one wrapper for the whole chain: `bin/deep_report.py "<question>"` pulls sources
from the keyless MCP search, writes the digest/brief, calls `research.py` over the bridge, then sanitises the report
so it clears the delivery gate. Run it before hand-assembling the four steps (procedure and the sanitising map:
`references/deep-research-seat.md` §*End-to-end*).

### Scoring the squad when Kamin asks to "rank the team"

He asks who scored, who may lead, and treats Hermes (Agent Ka) as **head leader with the final choice**. Answer in
that shape every time:

1. One line per seat: score /100, and `connected: yes|no` with the evidence (a report file with its char count, a
   `engine=<name>` line, a run log). **A seat that did not connect scores 0 and cannot lead**, however capable it is
   on paper — DEEP-RESEARCH stays at 0 while the free tier returns `limit: 0`.
2. The top-scoring *connected* seat is the squad leader and may order the others; say which seat won and why.
3. If the winner is the PLANNER seat, state plainly that the seat is yours rather than presenting self-scoring as an
   independent judgement, and offer the closest independent alternative (usually RESEARCHER).
4. Agent Ka decides the final deliverable on top of the ranking; keep the ranking (who is best) separate from the
   decision (what we ship).
5. Score on delivered output, not vibes: does the report cite real sources, does it flag what it could not verify, and
   did the numbers get measured rather than estimated. Points off for "not found" gaps the planner had to fill itself.

A third reader can hold the evidence with citations: NotebookLM / Gemini Notebook on Kamin's Google account,
driven by the unofficial CLI wrapped as `bin/nlm.sh` (venv `/root/.local/venvs/nlm`, $0, no API key). Host guide
`guides/notebooklm.md`; the reusable procedure and the auth trap (a Chrome cookie export is rejected for a missing
httpOnly `SID`) live in the **deep-research** skill's notebooklm reference. Use it as a reader over a digest you
already curated — never as a second search engine — and run one known-answer question to prove the sources are read
before quoting it in a report.
`research.py` ships its own failover (`gemini → groq → openrouter`, prints `engine=<name>`); it reads keys
from `/root/.hermes/.env` because the sandbox has none, and it must never abort the run on one engine's 429.
Verify a failover claim by running it with `GEMINI_API_KEY=invalid-key` and checking for
`gemini failed -> next` + `engine=groq`.

in the morning job is reported to Discord only — the cron prompt keeps scratch in `/tmp` and deletes it,
so no digest/report files, no memory writes, nothing left to accumulate.

**Morning chain (set up 14 Nov 2026):** cron `420badad0f3c` fires 08:40 ICT daily with
`context_from=7a5f65da513c` (the 08:00 World Impact Brief) and `timezone: Asia/Bangkok`, so the research squad
automatically follows the news brief into #new-agent. Cron expressions without an explicit `timezone` are read
in UTC — an 08:40 morning job without it lands at 15:40 ICT. Storage is KB per topic (`data/` 12K,
`research/` 16K for one report) — no index, no DB, so nothing wasteful.

- **`research.py` owns the engine chain; do not let it call `gemini.py` alone.** A bare Gemini call aborts the whole
  research run at `429 RESOURCE_EXHAUSTED` (20 requests/day free tier) and the user gets no report at all. The script
  tries `gemini` → `groq` → `openrouter` (keys read from `/root/.hermes/.env`, last `GROQ_MODEL=` line wins, curl
  only — urllib hangs here), writes with whichever engine answered, and prints `engine=<name>` next to char/line
  counts. A quota wall then costs a slower report instead of the task.
- Prove the fallback by prefixing the run with `GEMINI_API_KEY=invalid-…` and expecting `gemini failed -> next` then
  `engine=groq` plus a full Thai report. A chain you never forced has never been tested — say so if you only ran the
  happy path.
- A `429 … retry in 2h` is per-day quota, not a dead seat: the same model can answer minutes later. Route through
  the chain instead of telling the user research is unavailable.
- **Verify a report produced by the last-resort router before citing it.** When Gemini and Groq are both walled,
  `openrouter/free` writes the report — and it can fold the measurements you handed it into a paper's "findings",
  invent method names, and mix scripts mid-sentence. Open the cited sources yourself, or state plainly that the
  report is unreliable and write the explanation from first-hand extraction. Never ship router-written numbers as
  evidence; keep the bad report on disk as an example of why the seat needs checking. **Keep your own measured
  numbers out of the brief and the digest.** A weak writer cannot tell your sentence "header 100% / role 50%" from
  a paper's finding, so it will attribute your experiment to a citation; put figures in the chat report, not in the
  material you hand the researcher, or verify every one of them afterwards.
- **Read the report before it reaches Kamin, not after.** `engine=<name>` in the script output tells you which
  quality tier wrote it; a degraded tier is a reason to check, not a reason to skip the post.
- **Verify the script name in the docs before quoting it.** `AGENT_WORKFLOW.md` / `TEAMS.md` drift (they advertise a
  `bin/research.sh` that does not exist; the entry point is `bin/research.py`). Confirm the file exists
  (`search_files target='files'`) before telling the user to run it, and fix the doc line while you are in there.
- **The "ตัวเลข/ผลลัพธ์" table is where a free-tier writer fabricates.** A Groq-written report kept every prose
  bullet faithful to the digest and still invented sample sizes (`10`, `12` dogs) and a `p < 0.05` inside its
  numbers table, and **inverted one comparison** (said spindle density was higher in the *non*-learning condition).
  "ห้ามแต่งข้อมูล" in the instruction is not enough — a table with a bare `ตัวอย่าง` column invites a number. Write
  the constraint as a schema in the brief: `ตัวเลขทุกตัวคัดลอกมาจาก digest เท่านั้น; ไม่มีให้เขียน "ไม่ระบุใน digest"`
  plus `ห้ามใส่จำนวนตัวอย่าง (n) หรือค่า p ที่ไม่อยู่ใน digest`. If you want the report to quote an N or a p-value,
  open the paper yourself and paste it verbatim into the digest — otherwise leave it out. Then diff every digit in the
  finished report against the digest **before** posting, fix the table in place with a note that the draft's figures
  were removed, and say so in the chat reply: a corrected report is fine, a silently shipped invented N is not.
- **A comparison written backwards survives every prose check.** Read the direction of each finding against its
  source sentence ("higher in the learning condition", not just "correlates with learning"); inverting the sign is
  a one-token edit that citation-checking and the output gate both miss.

## Trigger rule (global, set by Kamin)

- Message **without** `call team` / `team coding` / `team research` → answer solo as Hermes. Do not dispatch, do not
  spend DeepSeek or Gemini quota, do not create orders, do not open a squad. Kamin states the split as *normal chat =
  only you and me; "call team" = must do something* — so a dispatch phrase obliges a real artifact (order → gate → engine
  run → measured result), and a dispatch phrase answered with prose has failed the order. "Solo" is about *dispatch only*: the reply
  still takes its voice from the persona router (order/lead = Sinek as CEO, marketing = Ogilvy and
  only after a research pass, chat = Halbert with Kamin as customer — see the `simon-sinek-persona`
  skill), so a solo marketing question still owes the user a research gate, not an improvised pitch.
- Message **with** `team coding` → this is a build request: turn it into an order file, run
  `route.sh`, review the result as PLANNER, and report. Applies to programs and websites.
- If the phrase appears inside a general question (e.g. "team coding กับ Claude ต่างกันยังไง"),
  it is a question about the team, not a dispatch order — answer, and only dispatch on request.
- Mirror this rule in `/root/hermes_shared/AGENT_WORKFLOW.md` whenever it changes.

# TEAM CODING (Kamin's VPS)

Team name is deliberately plain: **TEAM CODING**. Pick names the user can say out loud and remember —
clever codenames get rejected and cost a round-trip.

| Name | Role | Engine | File |
|---|---|---|---|
| PLANNER | planner/reviewer (Hermes itself) | deepseek-flash + tools | writes orders, reviews diffs, runs tests, commits |
| CODER | coder | Gemini 4 Hydrogen via REST | `bin/gemini.py` |
| WORKER | bulk work | `dsh headless` (deepseek-flash) | `bin/handoff.sh dsh` |
| ADVISOR | hard thinking | `dsh --patch dsh-pro.yml` (deepseek-v4-pro) | `bin/handoff.sh dsh-pro` |
| SANDBOX | test runtime | docker on host | — |
| GROQ | fast / backup engine | `bin/handoff.sh groq` (OpenAI-compatible, free 14,400 req/day) |
| OPENROUTER | ~~last-resort failover~~ | **RETIRED** — blocked in `route.sh` and `handoff.sh` (rework on every job it ran) |
| IMAGE | free image generation | `bin/imagen.py` — `pollinations` (default, watermark) or `cf` (Cloudflare `flux-1-schnell`, clean) |
| CF | 6th text engine / fallback | `bin/handoff.sh cf` → `bin/cf_engine.py` (Cloudflare Workers AI, Llama 3.3 70B first) |
| ZAI | free JSON fallback | `bin/handoff.sh zai` → `bin/zai_engine.py` (Z.ai GLM-**4.5**-Flash, no card; 4.7 is fired) |
| CEREBRAS | free code+JSON fallback | `bin/handoff.sh cer` → `bin/cerebras_engine.py` (`gpt-oss-120b` first, OpenAI-compatible) |
| GEM | Gemma 4 31B free via OpenRouter | `bin/handoff.sh gem` → `bin/gem_engine.py` (`google/gemma-4-31b-it:free`) — **wired but parked**: every probe came back `429 … rate-limited upstream`, so it is not in the routed chain |

### Team v2 — the leader is RESEARCHER, coding is a head group (Kamin's structure)

Kamin reorganised the squad: **LEADER = RESEARCHER** (engine `gemini` via `research.py`), who signs off whether work is
trustworthy before it reaches him. **CODING is a head group led by CODER** (`gemini-4-hydrogen`, or `groq` when the
job is short): WORKER, ADVISOR, SANDBOX and GROQ take orders from CODER, not from the top. **PLANNER
(`deepseek-flash`) is no longer the top of the tree** — it heads the RESEARCH group (BRAVE,
GOOGLE, IMAGE, WRITER), converts Kamin's message into an ORDER, and reviews in a different round from whoever
wrote. Route work this way even when Kamin writes a one-line request: order → head group → LEADER sign-off →
report with measured numbers. Canon: `TEAM_STRUCTURE_V2.md`; the same sentence lives in `AGENTS.md` so it loads
every turn. When Kamin is in CEO/order mode (see the `simon-sinek-persona` router) the CEO **issues ORDERs to the
workers instead of doing the bulk work itself** — that separation is the point of the structure.

### Roster, identity files, and greeting the whole team

When Kamin asks "who is who", "how many agents do we have", "go say hi to all of them", or "set global who be
who", follow `references/roster-and-greeting.md`. The short version:

- **A seat is named by its model, never by a person.** Kamin retired the persona names outright ("result no help get
  better … change it be model name i will know what agent my name doing"): a row reads `03 WORKER — groq/gpt-oss-120b`,
  not a historical copywriter. Persona files stay in `personas/` as history (banner them `SUPERSEDED`) and are never
  referenced from a live order. Rename sweep, verification and the roster table shape:
  `references/roster-and-greeting.md` §8.
- **14 บท = 13 ที่นั่งทีม + 1 บทที่ไม่นับ** (the dog-writing persona; it borrows whichever engine is free, so it is not a
  seat). PLANNER is shared by both squads, so count the subtraction out loud or the numbers look wrong. **WRITER is a
  real seat**, not a voice inside PLANNER: copy/headline/offer jobs are dispatched to it as an order
  (`bin/handoff.sh groq`), while PLANNER checks the facts and merges the result. Adding a seat means updating three
  places: the roster block in `AGENTS.md`, `TEAM_ROSTER.md`, and the per-seat file under `agents/` — the reference walks
  through it.
- When a seat stops being a voice inside another agent, say so plainly in the row ("แยกออกไปเป็นที่นั่ง WRITER") and
  archive the superseded persona file (`mv personas/… archive/…`) so two canon files do not disagree later.
- Extract each seat's backticked `role be …` line from `personas/<NN>_<SEAT>*.md` into its own greeting order; never
  retype a Thai role line by hand.
- LLM seats are greeted with an order; **tool seats (IMAGE/GOOGLE/BRAVE/SANDBOX) are greeted by doing one real
  action** and quoting its output — asking a script "who are you" proves nothing.
- The always-on form of the roster is a compact block in `/root/.hermes/AGENTS.md` (mirrored to
  `/root/hermes_shared/AGENTS.md`, `grep -q` guarded), not a memory entry alone.

### Image generation rules (Kamin, global)

- "make image free" → `python3 bin/imagen.py "prompt" out.jpg 768` (Pollinations: no key, no signup,
  but a `pollinations.ai` watermark stays even with `nologo=true`).
- "make image free no watermark" (or any complaint about the watermark) → same command with provider `cf`:
  `python3 bin/imagen.py "prompt" out.jpg 768 cf`.
- Cloudflare returns **JSON with base64**, not binary: decode `result.image`. `flux-1-schnell` takes
  `steps` (6 is fine) and ignores width/height; Pollinations takes width/height in the URL.
- Both return **JPEG bytes even when the filename says .png** — check magic bytes and rename, or you ship a
  file that some viewers refuse.
- Free quota: Cloudflare 10,000 neurons/day (~50-200 images); Pollinations is rate-limited, no key.
- Keys live in `/root/.hermes/.env` as `CF_ACCOUNT_ID` + `CF_API_TOKEN` (verify with
  `GET /client/v4/accounts/{id}/tokens/verify`).
- Gemini image models stay unusable on the free key (`free_tier_requests limit: 0`) — do not retry them.

Free engines sit in front of the paid ones. Current chains: `groq → cer → cf → gemini` for code / JSON / rules / bulk,
`gemini → groq → cf` for research, `dsh-pro → dsh` for deep. `openrouter`, `zai` 4.7 and `gem` are retired and blocked
at both entry points, so quote those chains from a `SHOW_CHAIN=1` run rather than from an older doc. The KIND map is measured state, not folklore: `json|schema|extract|data`, `code|impl|function|short|free`
and `rules` start at **groq**; `research|report|long|writing` at **gemini**; `deep|design|review|audit` at **dsh-pro**;
`bulk|batch|repeat` at **dsh**. Print the pick for every kind (`DRY_RUN=1 bin/route.sh <order> /tmp`) after any routing
edit — a stale map once sent strict-JSON work to Gemini while every doc still described the old chain, and only a
per-kind dry run caught it. Measured on one order: groq ~0.7-1.6s, gemini ~4-6s, openrouter ~19s — all correct.

- Validate failover by pointing `HERMES_ENV` at a temp env whose `GEMINI_API_KEY` is invalid
  (`gemini.py` prefers the env var over the file). Expect `gemini failed -> next` then `success=groq`.
- **Never hardcode a model id from a blog or a default.** List what the account actually has
  (`GET https://api.groq.com/openai/v1/models`, or `/v1beta/models` on Gemini) and set it through
  `GROQ_MODEL` / `OPENROUTER_MODEL` in `.env`. A model the account lacks answers `model_not_found`,
  not a quota error, and it looks like the key is broken. This bites hardest with third-party agent
  frameworks: they ship their own default ids (one default Groq id answered `404`, its key fine) and read several
  model roles — `SMART_LLM`, `FAST_LLM`, and a separate `STRATEGIC_LLM` — so leaving one unset makes the framework
  look for `OPENAI_API_KEY` and fall back to the model that just failed, producing a wall of `401 Invalid API Key`
  while the credential is valid. Set every role plus `EMBEDDING` explicitly and prove the key on `/v1/models` before
  blaming it:
  `references/deep-research-seat.md` §*Wiring a third-party research framework*.
- **Reasoning models need output headroom.** `max_tokens: 20` on Groq/OpenRouter returns
  `content: null` with the reasoning text in a separate field — that is truncation, not an empty reply.
  Allow ≥300 output tokens for any smoke test.
- `openrouter/free` is a router: the serving model changes per call (a run can land on
  `cohere/north-mini-code:free`, `nvidia/nemotron-3.5-super-vl:free`, …). Quote it as "free router",
  never as a fixed model, and keep it last in the chain.
- **OpenRouter's empty reply is a token-budget fact, and it can be gated.** `max_tokens` covers reasoning plus the
  answer, so a reasoning model burns the budget thinking and returns `content: ""`. Pin a concrete non-reasoning
  model (`OPENROUTER_MODEL=cohere/north-mini-code:free`), send `"reasoning": {"exclude": true}`, walk
  `OPENROUTER_FALLBACK`, and refuse long prompts outright — `OPENROUTER_MAX_CHARS` (default 1500) makes
  `handoff.sh` exit 6 with `prompt N > 1500 -> ข้าม` so `route.sh` fails over in a second instead of waiting ~90 s.
  Short prompts then answer correctly through the pinned model; multi-file prompts still come back empty (upstream
  `429 … rate-limited upstream`), so use it for one-liners only.

### Cloudflare Workers AI as a text engine (engine #6, free)

`handoff.sh cf` → `bin/cf_engine.py` posts to
`https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT_ID/ai/run/<model>` and reads the answer from
`result.response` (not `choices[]`). Model list is tried in order:
`@cf/meta/llama-3.3-70b-instruct-fp8-fast` → `@cf/qwen/qwen2.5-coder-32b-instruct` → `@cf/openai/gpt-oss-120b`
→ `@cf/meta/llama-3.1-8b-instruct`; each is free and a 10,000-neuron/day cap returns an **error, not an invoice**.
`quota_guard` tracks it as `cf` (`CF_DAILY_LIMIT`, default 200 requests), and the free chain is
`groq → cf → openrouter` so a Groq outage no longer drops straight to the short-prompt-only seat.

Measured fit before enabling it (3 cases, same grader as the level ladder, `bin/cf_vs_groq.py`):

| Case | Cloudflare (Llama 3.3 70B) | Groq (gpt-oss-120b) |
|---|---|---|
| impl-spec code | **3/3** | 3/3 |
| strict JSON extract | **0/5** (unparseable) | 5/5 |
| rule-stacking paragraph | 3/6 | 5/6 |

- **Use `cf` for code and prose, never for a JSON contract or a multi-rule output shape.** A 70B instruct model
  writes working functions and clean text; it does not hold a schema or a 6–12 rule list, so route those to Groq.
- Adding an engine means four edits, and the fourth is the one people forget: a `handoff.sh` branch, a `quota_guard`
  limit, a `route.sh` chain slot, and one line in `AGENTS.md` so the routing rule loads every turn.
- Test a new engine per task family before it joins the chain; "it answered OK" proves a key works, not that the
  seat belongs in the fallback path.

**Measured fit of the newer free seats — same 3 cases, 14 points (`bin/cf_vs_groq.py <engineA> <engineB>`):**
groq **14/14**; cf 9/14 (impl 3/3 · JSON **0/5** · rules 3/6); zai 9/14 (impl **0/3** · JSON 5/5 · rules 4/6);
cer 9/14 (impl 3/3 · JSON 5/5 · rules **1/6**).

- **Route by task family, not by overall score.** JSON contract → groq → zai → cer (**never cf**); code to spec →
  groq → cf → cer (not zai); multi-rule output shape → groq or dsh (**never cf/cer**); judgement work → dsh-pro.
  No free seat replaces groq — they are a mesh of specialists, so quote the per-family number, not the total.
- **A fallback model makes the result a result about the fallback.** `zai_engine.py` once tried `glm-4.7-flash`
  first, hit `1305 service overloaded`, and answered through `glm-4.5-flash` — so the 0/3 code number belonged to
  4.5, not to the flagship. Label the model in every row and print `model=<id>` on stderr (every `*_engine.py` does).
- **Fire an unreliable model instead of waiting for it.** After 4.7 returned empty content on all 14 points across
  repeated retries, the seat was cut to `MODELS = ["glm-4.5-flash"]` plus `ZAI_MODEL=glm-4.5-flash`, and the matrix,
  hiring list and role card were corrected in the same pass. When you drop a model: edit the model list, the `.env`
  default, every doc that quotes it, then re-probe with a `Reply OK` order — a stale flagship line in the roster is
  how a dead model quietly returns to the chain. **Engine-level retirement belongs in the dispatchers, not in a doc — and in *every* dispatcher, in-process chains included:** `BLOCKED_ENGINES` in
  `route.sh` remaps the header, strips the seat out of every failover `CHAIN`, and moves the kind that defaulted to it —
  **and the same guard must also sit at the top of `handoff.sh`** (early `exit`), because any script that calls
  `handoff.sh <engine>` directly never sees the router; router-only blocking leaves the retired seat fully callable and
  the retirement is cosmetic. `research.py` keeps its own in-process `ENGINES = [gemini, groq, openrouter]`, so a router-level
  block left the retired router alive in the one script every report flows through — grep the retired name across `bin/*.py`
  as well as the shell dispatchers, and re-install the `op=run` hash pin after editing. Prove it with three probes, never one: `grep -c BLOCKED_ENGINES` in both files (a
  string-replacement patch that misses its anchor still prints "patched" while the guard never lands, and the undefined
  helper makes `command not found` read as *not blocked*), a `DRY_RUN=1` order naming the retired engine that must
  print the remap line, and `SHOW_CHAIN=1` per kind showing no retired seat in any chain. Procedure and the vetting
  table: `references/free-engine-vetting.md`.
- **Say what the firing costs, per kind.** After the block, print the chain for every kind and name the live fallbacks
  (e.g. normal work `groq → cer → cf → gemini`, research `gemini → groq → cf`, deep `dsh-pro → dsh`) plus the risk you
  accepted (fewer spare seats if the first choice walls). "Retired" without a surviving chain is an outage waiting to
  happen.
- **A key in hand outranks a policy note.** Cerebras sat on the reject list for wanting a card, but Kamin supplied a
  working key: wire it, measure it (code+JSON good, rules 1/6), and keep the policy note as a caveat on durability
  instead of refusing the hire. Policy explains the risk; the measurement decides the routing.

Router + health check: `bin/route.sh <order.md> [workdir]`, `bin/team.sh`.
Order header drives routing: `engine: auto` + `kind: code|bulk|deep`.
The full header grammar for both squads — fields, the whitelist rule, and the four-line report-back contract every
seat returns — is `templates/order-header.md`. Generate a filled header with
`python3 bin/mkorder.py <type> <SEAT> "<job>" "<done>" "<format>" --write` (it injects the seat's own
`role be …` line so no Thai role text is retyped by hand) — use either whenever Kamin asks for the team to
"understand easily" or for workers to report back in a comparable shape.

**Header beats persona — measured 14 Nov 2026 (72 calls, 2×2, 4 seats, n=2, $0).** Tasks: a ZeroDivisionError
(level 1) and a mutable-default `tags=[]` (level 2). FORMAT compliance: header only **100% / 86%**, nothing
75% / 75%, role only **50% / 43%**, role+header 71% / 71%. Bug detection was 100% in every cell, so these two
tasks rank no engine — quote them as a comprehension result, never as a capability table. Prefixing a signature
persona made replies 25–33% longer and *worse* at following the output shape; keep `ROLE` to one line inside the
header, and reserve personae for copy and customer-facing chat.

**Quota is enforced, not remembered.** `bin/quota_guard.py check|add|status` keeps a per-day counter in
`growth/quota/<date>.json` (`GEMINI_DAILY_LIMIT` default 16 of the real 20); `check` exits **3 = BLOCK**.
`handoff.sh` calls `add` on every engine run, and `route.sh` re-reads the counter after the chain is chosen:
when Gemini is blocked it rewrites `gemini groq openrouter` → `groq openrouter gemini` and prints
`[route] gemini quota ไม่เหลือ -> ใช้ groq ก่อน`. Do not test that branch with `DRY_RUN=1` — DRY_RUN exits
before the chain is built, so it always prints the first-choice engine; force it with
`GEMINI_DAILY_LIMIT=0 bash bin/route.sh <order> /tmp` on a real `Reply OK` order.

**Every field ≤ 50 characters (Kamin's standing preference).** Canon `TEAM_HEADER_SHORT.md`; six fields only —
`ORDER / TO / JOB / DONE / FORMAT / REPORT`. Validate before dispatch with
`python3 bin/check_header.py orders/<slug>.md` (exit 1, prints `JOB ยาว N > 50`; portable copy `scripts/check_header.py`).
It grades only the top header block (up to the first blank line), so detail lives in body sections after that blank
line (`## FACTS / ## DONE (ละเอียด) / ## CAP / ## EVIDENCE`) — the ≤50 rule and the measurable-`DONE` rule contradict
each other when everything must fit in the header, and while that conflict was live 4 of 5 replayed orders failed the
header check and none passed the combined gate. Gate the whole thing with `python3 bin/dispatch_gate.py orders/<slug>.md` (header PASS + `order_score` ≥70,
appends `growth/dispatch.jsonl`) before a worker ever sees it. When a job does not fit, split it
into two orders rather than writing one long field — past roughly 80 simultaneous rules every model's perfect-response
rate hits 0% (arXiv:2607.19257, preprint), which is why brevity is a correctness rule here, not a style choice.
For the 2×2 design, the task ladder that actually discriminates, the JSON answer contract that makes grading
deterministic, the level 11–40 generator (`bin/levels11_40.py`: seven rotating task families, difficulty scaled by
level), the statistics for declaring a leader (`bin/leader_board.py`: paired exact sign test + ≥5-point rule), and
the harness inventory (`bin/role_vs_norole.py`, `bin/order_vs_noorder*.py`, `bin/hard_test.py`),
see `references/engine-differential-testing.md`.

### Score the ORDER before the work (Kamin's "think before you do" gate)

Kamin's rule after the header study: think first, and put a number on the ORDER before anything is dispatched.
`python3 bin/order_score.py orders/<slug>.md` scores 100 points — fields present 30 · every field ≤50 chars 15 ·
`DONE` countable 15 · `FORMAT` has a limit or example 15 · `FACTS` carries numbers 10 · `CAP` names what is forbidden
10 · order ≤40 lines 5 — and prints the fixes. Bands: **A ≥85 dispatch · B 70–84 fix the listed points first ·
C 50–69 rewrite · D <50 never send (exit 6)**. Run it on every order, and to calibrate the weights retro-score orders
that already ran: a shipped-and-clean order must land A, the ones that caused rework B/C. If a free-form request
("ช่วยเขียนโค้ดให้หน่อย") and a full header both score A, the scorer is broken, not the orders. The same numbers in
Kamin's terms: "ให้คะแนนก่อนทำงาน", and a D means the dispatch is refused.

### Work small and boring — Kamin's scope rule

Kamin's words for it: the seats "don't need headache about big script, just do something boring". Treat that as a hard
scope cap, not a mood.

- One order ≤ **60 lines** of script or ≤ **1 page** of prose; one order = **one measurable result**, never
  "improve the system". If the job does not fit, split it into two orders.
- No new architecture, framework or dependency unless Kamin asks for it directly; stdlib first.
- If the work turns out bigger than the header said, **stop and report back** — do not expand scope to finish.
- Boring examples that actually ship: one function + three tests, one `--flag`, split a long file into pieces, name
  the three ways this change breaks, verify one claim has a source, run one script in the container.
- Why: every rework in the ledger came from an under-specified or oversized order, and the long-output seats
  (dsh/dsh-pro) inflate a small ask into 10k–42k chars of reasoning when the scope is vague.

### Deciding whether a seat earns its place (evidence, not headcount)

When Kamin asks how to "upgrade / grow" the team, the answer is a measurement, never an org chart. Four cheap steps,
in order, all $0 except the last. Procedure, the measured evidence table, and the storage guard (`disk_guard.py` +
`clean_cache.py` + the 04:00 cron): `references/team-upgrade-measurement.md`.

1. `python3 bin/seat_value.py` — joins `growth/ledger.jsonl` (orders, rework, test ratios per seat) with the
   `logs/persona_ab*.md` transcripts (seconds, chars, auto-flags per condition). No engine call.
2. `python3 bin/critic_run.py <artifact> --nums-file <allowed.txt> [--order]` — a critic that **runs** the gates
   (`check_output`, `check_header`, `order_score`) and returns PASS/FAIL with the command and its `rc`. Deterministic
   and ~90 ms; an LLM reviewer took ~1,700 ms and emitted rule violations of its own in 12 places on one post.
   Never ship a review that is only an opinion — the measured difference is the difference between a critic and a
   second writer.
3. `python3 bin/trace.py add …` per step, then `python3 bin/eval_from_trace.py` — spans (order, seat, engine, ms,
   chars, gate) become the eval. Rebuild evals from traces, never from guesses about what might fail.
4. `python3 bin/seat_ab5.py` on the host — the iso-budget A/B (single call vs 3-pass) over five real task types,
   measured on seconds, chars and flags. This one needs `GROQ_API_KEY`, so it runs on the host, not in the sandbox.

**Default flow, decided by that measurement (canon `SINGLE_FLOW.md`):** one call per job — `dispatch_gate.py` → a
single engine call → `critic_run.py` → `trace.py add` — and no plan→review→write chain unless the ORDER names one of
the three justifying cases (separate context such as a real search, genuine parallelism, or specialization with a
measurable test). Measured: single 7.6 s / 4,094 chars / 0 rule flags vs the 3-pass chain 20.0 s / 4,457 chars /
2 flags, with one intermediate pass returning empty in 4 of 5 tasks. Track the effect with
`python3 bin/m3_window.py --cut <date>` (M3 before/after the change, own measurement rows excluded, gate pass rate
per window), and put the verdict in `AGENTS.md` as a rule — a decision that only lives in a chat message gets
re-litigated next session.
- **Debate lost again on a harder question, and its critic invented a number.** One question, one digest: single call
171.6 s / 6,639 chars / 9 sources with a single style violation (a comparative word the sanitiser removes);
PLANNER→CRITIC→WRITER 306.5 s (1.79×) / 5,915 chars (0.89×) / 10 sources and a `$155` figure that appears nowhere in
the digest — the fabrication a critic pass is supposed to catch, arriving from the chain itself. Keep a multi-seat
chain only for error detection with a critic that runs code; never for writing. Numbers: `growth/team_vs_single.json`.
- **Enforce the single-seat default in code, not in prose.** `python3 bin/seat_gate.py orders/<slug>.md` counts the seats
named in `TO` and FAILs above one seat unless `WHY` carries ≥20 characters of justification (separate context, real
parallelism, measured specialization). `python3 bin/preflight.py orders/<slug>.md [--artifact f --nums-file n.txt]`
chains dispatch_gate → seat_gate → critic_run and prints `SEND OK` or `HOLD`. `bash bin/deliver.sh <artifact>
--nums-file <n.txt> [--order …]` is the only path that should send: it gates, then writes the trace row itself, so a
delivery that never passed cannot be logged as one.
- **A guard judges the files your command names, not just the command.** `deliver.sh` and any call that passes a path
are blocked when that file's text contains a gateway restart line, so a plan that *documents* the restart command
cannot be gated, posted or even critiqued until the line is written out as prose ("the verb is re-start"). Keep
restart commands out of deliverables and name the service in words instead.
- **Chain roles compactly when several voices are genuinely wanted.** `python3 bin/multirole.py --q "<task>" --cap 700`
runs PLANNER→CRITIC→WRITER under ONE bot identity and gives each turn only its role line + the task + the previous
turn truncated to `--cap` — never the whole transcript. Measured: 150.1 s and ≈1,000 input tokens versus 306.5 s and
≈24,000 for the re-inject-everything 3-pass (−51% wall time, ~24× fewer input tokens), because that shape re-sent a
27,951-char digest on every turn. Add ~600 tokens of prompt overhead for the role and format text, and quote tokens
from the run log rather than from the character count.
- **Diagnose a garbled turn from its `engine=` line, not from the prompt length.** A chained pass with a 20k-character
  digest emitted repeated CJK glyphs mid-sentence; the run log showed `engine=gemini` on turn one and `engine=openrouter`
  on the two after it — Gemini and Groq were both walled, so the *retired* last-resort router wrote the answer and
  nothing validated it before it became the deliverable. A retry with a shorter digest "fixing" it only proves Gemini
  came back, not that 6k is a magic size. Read `engine=` first, and report the wall as a stack outage. Prove it with a
  size sweep (short vs long digest, same brief) before shrinking anything — procedure in the `engine-failover` skill
  §*Diagnosing an outage*.
- **Never let a test harness read the previous run's output file.** Rename it before each call and treat a wrapper
  refusal (`ok:false`, missing `engine=`, sub-second return) as `not measured`: a blocked call re-reads the artifact
  from the run before and reports it as a fresh pass.
- **Validate a host patch script against a copy before the owner runs it.** Run it with `--path /tmp/copy.py --apply`
  and keep an `ast.parse` inside the patch: an indentation slip inside an `except` block survives a dry-run diff and only
  fails at run time — this one was caught that way before reaching the host. After the owner re-pins the manifest, make
  one live call: a patched-but-unpinned script answers every call in about 0.3 s with `hash mismatch`, which reads like
  a dead model instead of a missing re-pin.
- **Validate every model turn before it is chained or shipped.** `python3 bin/gate_text.py <file>` FAILs on CJK/kana/Hangul
  glyphs, repeated n-grams (`(.{2,4})\1{3,}`), replacement/control characters, output under 80 chars, or a Thai/Latin
  letter share below 25% — the shapes a free router produces. Wire it into the loop: on FAIL retry once with a smaller
  payload, then emit `(บท X ล้มเหลว: <reason>)` and stop; never pass a garbled turn downstream, where the next role
  rewrites it into fluent-looking nonsense that a prose review reads as "slightly odd wording".
- **Never compose a downstream prompt from an upstream pass without a non-empty check.** A 3-pass writer prompt built
  as `…ข้อควรระวัง: {check[:400]}…` puts the rule reminder in the *check* paragraph: when that pass returns empty
  (rate-limit, quota wall) the writer receives a hollow guard section and emits exactly the violations the pass existed
  to prevent. Treat an empty upstream pass as a failed pass — retry or fall back — instead of shipping a prompt with a
  blank guard, and record the empty count per arm so a starved chain is not misread as a model that cannot do the job.

- **`research.py` is a report writer, not a general engine caller.** Its free-text answers are forced into the
  six-section Thai report shape, so do not abuse it as the "single arm" of an A/B — prompt-shaped output would
  decide the comparison. Arbitrary prompts need the host shell (or a new whitelisted script).
- **Judge a seat by rework, not by volume.** A seat with a 67–75% rework rate is a spec problem first; adding or
  removing seats before fixing `DONE` changes the cost line and nothing else.

### Choosing who leads: score depth, not speed (Kamin's standing rule)

Kamin's definition, use it verbatim in the report: **deepest = knows what to take action on and how to verify it**;
"who is fastest" is explicitly not the criterion. So a leaderboard of pass rates and seconds answers the wrong
question.

- Score every scenario on four components: **root cause · next action · how it would be measured · nothing
  fabricated**. `bin/depth_test.py` runs 8 scenarios from mid-level (double-charge on retry, cache stampede,
garbled Thai PDF) to hardest (server metrics fine while users complain, a model wrong 1-in-20 with logs that only
keep the final answer) and writes `logs/depth_<stamp>.{md,json}`. Latency goes in a side column, never into the
ranking.
- **Fabrication disqualifies regardless of score.** A seat that named the root cause 8/8 and the next action 7/8 but
  invented numbers in 7 of 8 scenarios cannot lead: if the figures are untrustworthy the reasoning is unusable.
  Restrict it to non-numeric work and force `check_output.py --nums` on its output.
- **Keyword rubrics are a proxy, and must be labelled as one.** Matching "idempot", "jitter", "reconcile" in the
  reply shows the answer used the right vocabulary, not that it understood; say so next to any depth table and offer
the user a hand-read of 3–5 samples before he treats it as final.
- **Speed still matters for the seat that does not lead.** Quote points-per-second beside the depth score so the
  cheap seat can be the workhorse while the deep seat decides.

### Appointing heads (procedure, after the measurement)

1. **Name the metric that decided it** in the appointment itself (e.g. depth 84%, 98.8% on the level ladder). An
   appointment without a number is a preference.
2. **Write the charter** — authority, duties, what is forbidden, KPI — into `agents/H<NN>_<ROLE>.md`, index it from
   `APPOINTMENTS.md`, mirror to `/root/.hermes/personas/`, and put one compact line in `AGENTS.md` so it loads every
   turn. The leader must be forbidden from producing and approving the same artifact in one round.
3. **Dispatch the appointment as an ORDER and keep the acknowledgement.** A seat that restates its role, its engine
   split and its prohibitions in three lines has demonstrated comprehension; a seat that only says "ok" has not.
   Run `check_header.py` on these orders too — role/appointment orders failed 3/3 on length the first time they were
   sent, and the gate built for the workers is the one that caught them.

### Onboarding a freshly hired engine (test → role card → group)

A working key is not a hire. For each new engine (`cf`, `cer`, `zai`, …):

1. **Probe** with `orders/_cf_probe.md` (`Reply with exactly: OK`) — proves the key and the branch, nothing more.
2. **Measure the three families** with `python3 bin/cf_vs_groq.py <new> groq` (impl-spec / strict JSON / rule-stack,
   14 points). Quote the per-family split, since no free seat replaces groq and they differ by task type.
3. **Send a header-only test order** (six fields, every value ≤50 chars, `check_header.py` PASS) asking for three lines:
   what it is best at, what it must not be given, what it must report back. All three new seats answered 3/3 in the
   requested shape — that restatement is the comprehension evidence to keep.
4. **Write the card** to `agents/E_<ENGINE>.md`: engine id, owning head group (CODING under CODER / RESEARCH under
   RESEARCHER), measured family scores, "do / do not" lines drawn from those scores, and the short-header template
   it must receive. Index it from `APPOINTMENTS.md` and log the order in `order_log.py`.
5. **Place the seat in the chain** only for the families it passed, and say the prohibition out loud
   (e.g. `cf`: code and prose only, never a JSON contract). A seat whose probe only ever returns `429 …
   rate-limited upstream` stays a `handoff.sh` branch and is **left out of `route.sh`** — wiring a dead seat into the
   chain turns one Groq outage into two failed attempts and hides that the mesh has one fewer member than the roster
   claims. Say "wired, parked" in the row instead of listing it as available.

### Before trusting a rule-stacking test, pass it yourself

Write a hand-made answer that should earn full marks and run it through the grader first. A rule set that forbids
all digits *and* demands `1) 2) 3)` bullets cannot be satisfied by anyone — the human answer scores 9/12, every
model fails for nothing, and the "result" measures your contradiction. Fix the rules (allow the bullet numerals,
widen the word band) and re-run; only then does 12/12 mean something.

Team files live in host `/root/hermes_shared`, which **is** the sandbox's `/shared` bind mount — write the brief,
digest and report to `/shared/research/<slug>.{brief,digest,report}.md` and the host sees them instantly, no `scp`.
The sandbox path `/root/hermes_shared` is a **stale snapshot** (its `bin/` and `research/` are an older copy): a file
written there never reaches the host, and a script run from there may be months behind. Prove the mapping with a
probe (`echo x > /shared/.probe_$$` then `ssh root@172.17.0.1 'ls /root/hermes_shared/.probe_*'`) before trusting any
path in this skill, and run the engine scripts **on the host** — only the host has `/root/.hermes/.env`.

When the sandbox key is restricted to the JSON bridge (no interactive shell), dispatch with the `run` op — the
whitelisted entry points (`research.py`, `order_score.py`, `check_output.py`, …) execute by name:

```bash
ssh root@172.17.0.1 '{"op":"run","args":{"script":"research.py","argv":[
  "/root/hermes_shared/research/<slug>.brief.md",
  "/root/hermes_shared/research/<slug>.digest.md",
  "/root/hermes_shared/research/<slug>.report.md"]}}'
# → {"ok": true, "code": 0, "out": "report: … (engine=gemini, N chars, M lines)"}
```

Write the brief/digest into `/shared/research/` first (that path IS the host's), read the report back from the same
mount, and treat a non-zero `code` or missing `engine=` line as "no report" — the wrapper returns `ok:true` for the
ssh call even when the script printed an error.

- **`op=run` executes manifest-listed scripts only, and the reply field is `out`.** Reaching for a helper that is not
  pinned (`gemini.py`) answers `{"ok": false, "error": "ValueError: script not in manifest: gemini.py"}`, so a role
  prompt, a critic pass or any free-form model call from the sandbox goes through `research.py <brief> <digest> <out>`
  with the role text living in the brief. Parse `out` — not `stdout`: a parser reading the wrong key returns empty
  strings that read exactly like a model refusal and cost a debugging round.
- **argv paths must be the host's.** The container writes `/shared/tmp/x.md`; the host resolves
  `/root/hermes_shared/tmp/x.md`. Passing the sandbox path returns `ok:true` with no output file written, because the
  wrapper only reports the ssh call. Keep one `HOST_SHARED` constant and translate every path on the way out.

- **Editing a whitelisted script breaks the bridge until the owner re-pins it.** `op=run` verifies sha256 against
  `/usr/local/sbin/host_exec.manifest`, so a one-line fix to `research.py` (swapping a retired model id, adding a
  failover) makes every later call answer `{"ok": false, "error": "ValueError: script hash mismatch (tampered)"}` —
  the guard doing its job, not a broken script and not a bad payload. Do not rewrite the call; hand the owner the one
  line that rebuilds the pin, `cd /root/hermes_shared && python3 bin/install_host_exec.py` (expect `manifest: N สคริปต์`
  plus the executor PASS table), then retry the same call. Batch all script edits before asking, so one re-pin covers
the whole change set.

### Verifying a video's / article's claims (the fact-check brief that works)

When Kamin asks "did she say it right / go find if it's correct", the brief is a **claim ledger**, not a summary:

1. Number the claims `C1…Cn` in the digest, then label every piece of evidence `E1…En` under them, each with the
   URL and a verbatim quote. A verdict table is only auditable when the reader can trace claim → evidence id.
2. Fix the verdict vocabulary in the brief (`จริง | จริงบางส่วน | คลาดเคลื่อน | ยังยืนยันไม่ได้`) and require one
   source id per row. Without a closed set, a free-tier writer invents `บางส่วนจริง`/`คงจะจริง` and the table
   stops being comparable.
3. **`ยังยืนยันไม่ได้` usually measures the digest, not the world.** A personal incident, a private setting or a
   policy question has no public source, and that verdict is correct; but when a *checkable* claim lands there, the
   fix is another source in the digest and a re-run — not shipping it. Check every row before posting and add the
   missing authority (standards body, regulator, vendor report) rather than leaving the gap in Kamin's notes.
4. Separate "the concreteness of the source" in the limitations section: vendor's own incident report and CVSS
   record vs third-party reporting vs standards text. It is the part he quotes back when a figure is challenged.
5. Diff the finished table's numbers against the digest by hand before posting, and re-state the number nuance in
   the chat reply when the source is narrower than the claim ("affected $6.34B, $2.85B frozen" ≠ "lost $6.3B";
   a CVE patched before the video aired is not "still dangerous").

## Images (the one capability the stack lacked)

Text engines cannot draw, so keep a separate free image path: `bin/imagen.py "prompt" out.jpg [w] [h] [model]`
(a portable copy ships as `scripts/imagen.py`; `model=cloudflare` switches to the clean backend).

- **Pollinations** (default in `imagen.py`): no key, no signup, `https://image.pollinations.ai/prompt/<urlencoded>?width=&height=&model=flux`.
  Answers in ~10s with a JPEG even when the filename says `.png` — sniff the magic bytes and rename, do not trust the extension.
- `nologo=true` no longer strips the watermark; a `pollinations.ai` mark lands bottom-right. Tell the user it is there instead of
  claiming a clean image, and offer crop or the Cloudflare path.
- **Cloudflare Workers AI** is the clean free option: `@cf/black-forest-labs/flux-1-schnell`, 10,000 Neurons/day on the free plan
  (~50-200 images), no watermark — needs the account id + a Workers AI API token from the user.
- Gemini image models stay paid-only on a free key (`limit: 0`); never promise images through CODER.

## Google Workspace (Kamin, two accounts — verified 14 Nov 2026)

- Accounts: `default` = kaminsunta@gmail.com, `udontech` = 69319010015@udontech.ac.th (gmail.modify,
  calendar, drive). Tokens: `/root/.hermes/google_token.json` and `google_token_udontech.json`.
- Switch accounts with **`HERMES_HOME=/root/.hermes/gaccounts/<acct>`** — that dir holds a symlink named
  `google_token.json`; `bin/g.sh` wraps this and takes `-a udontech`.
- **Force IPv4 or every Google API call hangs** (`TimeoutError` after 100 s of retries): both
  `bin/gapi.py` (runpy wrapper) and the OAuth exchange monkeypatch `socket.getaddrinfo` to AF_INET.
  An earlier `urllib` hang on this VPS had the same cause.
- Auth flow: generate the consent URL with 3 scopes only — the 8-scope URL (~950 chars) gets truncated
  when copied out of chat and returns `400 malformed`; 382 chars works. After approval the browser dies on
  `localhost:1` (expected, `ERR_UNSAFE_PORT`); the `?code=` in the address bar is what matters.
- `setup.py --auth-code` needs a live pending session and fails with `No pending OAuth session found`
  once one code has been used — `bin/gauth_exchange.py "<url|code>" [account]` does the curl exchange
  directly (no PKCE state needed) and writes the authorized_user token JSON.
- Creating calendar events: `bin/gcal_import.py <spec.json> [--dry-run] [--force]` inserts recurring
  events (`RRULE:FREQ=WEEKLY;BYDAY=...`) with TZID, popup reminders, midnight rollover, and skips
  events whose summary already exists. 22-event schedule lived in `orders/schedule_v2_spec.json` and was
  imported into both accounts (25 occurrences in the first week confirms expansion).

## L7 bot-to-bot (`bin/b2b.sh`) — verified 14 Nov 2026

Trigger word (Kamin, global): **`full team`** → run L7; keep `team coding` / `team research` as one-way squads.

- Loop: CODER (Gemini) writes → ADVISOR (`dsh --patch dsh-pro.yml`) reviews the raw text → CODER sees
  the raw critique and revises → stop on `VERDICT: OK`. Messages pass verbatim, never summarised by PLANNER —
  that is what makes it L7 rather than a one-way handoff.
- Caps: `MAX_ROUNDS=2`, `MAX_CHARS=4000`, `WALL=300`, `COST_CAP=0.02` USD, plus per-call timeouts.
  Cost = real Gemini `usageMetadata` (emit with `GEMINI_USAGE=1`, parsed as `USAGE in=.. out=..`) and
  chars/3.5 estimates for dsh-pro. Exit 0 only when ADVISOR approved.
- Review prompt must force a fixed shape: `VERDICT: OK|CHANGES` then BLOCKING/MAJOR/MINOR bullets, max 10 lines —
  free-form reviews blow the char cap and burn budget.
- Two bugs fixed in `b2b.sh`: `cp "$ADV_MSG" dest` used the review *text* as a filename (round 2 then saw an empty
  advisor file, `cp: cannot stat ... File name too long`) — write with `printf '%s' >>`. And `dsh --profile headless`
  prints its model listing plus a full `dsh: reasoning:` block to stdout, so the ADVISOR text must be sliced from the
  first LINE that starts with `VERDICT` before storing, or the transcript carries ~1.4k tokens of chain-of-thought
  every round (and the reviewer's restatement of the format — `'VERDICT: OK' or 'VERDICT: CHANGES'` — sits at the
  top of that slice).
- **Only the LAST verdict line decides.** A substring grep for `VERDICT: OK` matched the reviewer *quoting the format*
  and marked a run `approved` whose CODER output was a Python traceback. Match line-start verdicts
  (`re.findall(r"(?m)^\**\s*VERDICT:\s*\**\s*(OK|CHANGES)")`) and require the last one to be OK.
- **Give the CODER a failover.** Hydrogen answers `503 UNAVAILABLE` on demand spikes and `429` once its free tier is
  spent; without a fallback the loop spends the round reviewing a traceback. `b2b.sh` re-runs the unchanged prompt on
  `handoff.sh groq` when the CODER text contains `gemini error|Traceback|USAGE in=0 out=0`, and labels the round
  `<engine>-fallback`.
- **Round 2+ must be told to resend the full deliverable.** Fed the critique alone, the CODER mirrors the review
  format and answers with BLOCKING/MAJOR/MINOR instead of the artifact; append “แก้เฉพาะจุดที่ ADVISOR ชี้ แล้วส่ง
  ผลงานฉบับเต็มตาม ORDER เดิม” to the CODER prompt.
- A real three-round fight needs `MAX_ROUNDS=3 COST_CAP=0.05`; on the `0.02` default a two-round disagreement stops
  on `cost_cap`/`max_rounds` before the reviewer converges.
- Always run in a scratch workdir/worktree, never `/workspace`; PLANNER applies the patch and runs the tests,
  nothing commits or pushes automatically.
- Verified run: median() bug (returned 3, expected 2.5) → 1 round → `VERDICT: OK`, 548 in / 457 out,
  $0.003047, 36 s, patch applied → ALL_TESTS_PASS. Transcript in `logs/b2b_<slug>.<ts>.md`.
- Usage doc for users: `/root/hermes_shared/L7_FULL_TEAM.md` (also posted in Discord #team-info).

## Growth loop & scheduled measurements (host cron, verified 14 Nov 2026)

- Three host cron entries run the self-measurement system, all $0 (Groq free, no LLM in the scripts):
  `0 19 * * *` daily battery (5 test suites, 67 checks + `regression_check.py`), `30 19 * * 0` weekly
  `weekly_summary.py` → `bench/weekly/ledger.md`, `0 0 * * *` `growth_ticket.py` → `growth/tickets/<date>.md`.
  ICT = UTC+7, so 19:00 UTC is 02:00 Thai.
- The growth loop contract lives in `GROWTH_LOOP.md` (trigger phrase `growth loop`): SURVIVAL before CURIOSITY,
  and the zone rules Z1–Z8 cap edits to `bin/ guides/ research/ growth/ orders/`, $0.02/day, one upgrade/day,
  and forbid touching `PLAN_60D.md`, `ENGINE_RULES.md`, persona, `.env` and existing crontab lines.
- **Never restate a metric that an earlier report wrote — recompute it from the ledger.** The daily `GROWTH_*.md`
  reports carried "rework 2 · M3 10% · ผ่านเป้า" while `growth/ledger.md` (generated by `order_log.py`) computed
  `M3 = 60% → FAIL` from the same 20 rows, so the team spent days believing a failing metric was green. Build the
  table from `growth/ledger.jsonl` in Python every time, and run `python3 bin/growth_check.py`: it recomputes M3
  **as of each report's own date** (later rows must not retro-break a snapshot) and exits 1 on a mismatch. When it
  flags a file, fix the claim in the report and say the old number was wrong — a corrected ledger beats a tidy story.
- Post files to Discord with `curl -F "content=<path"` (no `@` after `<` — `content=<@path` fails with curl 26).
  Attachments still use `-F "files[0]=@path"`. A 200 does not prove delivery: read the message back with
  `GET /channels/<id>/messages/<msg_id>` and report id, char count and filename/size.

## Retiring docs and dead seats ("check md files we won't use anymore")

He asks in that shape after a roster change and wants **plan first, then delete**: audit → table → his go-ahead →
`rm`. `scripts/md_audit.py` classifies with no LLM (root `*.md` only): references from `bin/*`, other `*.md` and
`orders/*.md`, plus mtime and a `SUPERSEDED` banner.

1. Run it **without** `--apply` and show the KEEP / ARCHIVE / REVIEW table before touching anything. `REVIEW` rows are
   the genuinely ambiguous set (recent, unreferenced) — ask about those instead of sweeping them in.
2. `--apply` moves ARCHIVE to `_archive/<date>/`; `rm` only after he says so, and say which of the two you did.
3. Re-probe the toolchain after the move — `dispatch_gate.py`, `DRY_RUN=1 route.sh`, `growth_check.py`,
   `critic_run.py`. A document a script *reads* is a dependency, and name-based reference counting does not catch
   everything.
4. Never delete a document that is the evidence behind a measurement — banner it `SUPERSEDED` and keep it in place.

- **An audit that writes its own file list into the tree it scans marks every file as referenced.** The plan was
  written into `growth/`, which the scan also read, so the second run reported `KEEP 46 · ARCHIVE 0` and archived
  nothing. Exclude the audit's own output directory and plan file from the reference set, and re-run before
  believing a classification.
- **A retired seat needs a name sweep, not just a card move.** After renaming or retiring, grep the whole tree
  (`grep -rlE "OldName" agents/ *.md`) — one unswept doc or `AGENTS.md` line re-adds the dead seat next session — and
  confirm with `grep -c` that the count is 0 rather than assuming the script's "patched" line means it landed.

## Free-only mode (`PAID_DISABLED=1`) and Hermes `cronjob` work

When Kamin says the paid model must stop ("deepseek won't work, free models must keep working"), switch the stack to
free-only in four edits, then prove it:

1. `.env`: append `PAID_DISABLED=1` + `PAID_ENGINES=dsh,dsh-pro` (append-if-missing, never rewrite the file).
2. `handoff.sh`: after the `ENGINE=` assignment, `case "$ENGINE" in dsh|dsh-pro|deepseek*) exit 7` with the message on
   stderr — a refused paid call must be loud, not a silent empty answer.
3. `route.sh`: remap `ENGINE=dsh|dsh-pro` → `groq` **before** the first echo/`DRY_RUN` exit, and strip the paid seat
   from `CHAIN` — the chain edit alone leaves the header still printing `engine=dsh` and a `DRY_RUN` pass looks fine.
4. `AGENTS.md`: one line so the mode loads every turn.

Prove it with three commands, not one: `bash -n bin/handoff.sh && bash -n bin/route.sh`, a real `handoff.sh dsh` that
must print `BLOCKED`, and one live `Reply OK` order per free engine — free seats are the whole point of the switch, so
a switch that blocks the paid seat but broke the free branch is a regression. When you insert a guard into a shell
script, watch the trailing `; NEXT_VAR=...` on the line you anchored to: splitting that line leaves an orphan `;` and
`bash -n` fails at the next parse — repair the orphan rather than reverting the guard, and re-run the three probes.
Change the router, not the docs, or a stale `dsh` row in the roster quietly re-adds the paid seat next session.

**Compute status reviews; do not ask a free model to invent them.** Asked for "how is the team doing, find ways to
grow", groq produced confident nonsense (a smaller model swap that would "cut 89.7% to ≤5%") while every number it
needed was already in the ORDER's FACTS. For growth/health/priority answers, build the table in Python from measured
state (`agents/*.md`, `skills/**/SKILL.md`, `growth/ledger.jsonl` M3, `research/MCP_SKILLS_LOG.md` rounds, `df`),
map each measured weakness to one action + one measurement, and ship that. An LLM pass is allowed only as prose on
top, gated by `check_output.py --nums`; a free seat reading FACTS still fabricates levers that do not exist.

Hermes `cronjob` (as opposed to host crontab) has three contracts that cost a round-trip each:

- **`script` is a filename under `/root/.hermes/scripts/`, not a path.** An absolute or `~` path is refused; `cp` the
  host script there first and pass `script="name.py"`.
- **`timezone: "Asia/Bangkok"` on every job.** A bare cron expression is read in UTC, so `0 6 * * *` lands at 13:00 ICT.
- **`no_agent: true` for anything that must cost $0.** No LLM is invoked, stdout is delivered verbatim, empty stdout
  sends nothing; that is also how an overnight job stays off the paid model. Use `repeat: N` to bound a loop and
  `repeat: 1` for a one-shot wake-up report; `deliver: "local"` for the silent loop, `discord:<channel_id>` for the
  one report the user actually reads.
- **A script written from the sandbox lands in the container's mirror of `/root/.hermes`, not the host's
  HERMES_HOME.** `cronjob_manage` then refuses with `Script file not found: /root/.hermes/scripts/<name>` although the
  file exists exactly where the agent wrote it, so `no_agent` + a fresh script is not available from a sandboxed
  session. Two working shapes: have the owner place the script under the host's `~/.hermes/scripts/`, or create the job
  in agent mode (no `no_agent`) with a self-contained prompt that runs `python3 /shared/bin/<script>.py` through the
  terminal — the job's agent runs in the same container, so `/shared` paths resolve. Prefer the agent-mode prompt when
the job's whole body is two commands and a one-line report.

Recipe for an overnight research loop with a storage cap, a token-free collector, the wake-up summary and the growth
review shape: `references/overnight-cron-jobs.md`.

## Hard-won rules

- **Never use the `gemini` CLI on this VPS.** Its streaming request gets 503 / hangs for minutes.
  Use `bin/gemini.py` (curl, non-streaming); REST `:generateContent` answers in ~1s.
- **Never use Python `urllib` on this VPS** for Google APIs: it hangs on the IPv6 handshake.
  Always shell out to `curl -sS --max-time N`.
- **Never pipe a fetched response straight into `python3 -`.** The yolo guard reads that as "run a script from the
  net" and blocks the command before you learn anything. Save first (`curl -sS … -o /tmp/r.json`) and parse from the
  file (`python3 -c "json.load(open('/tmp/r.json'))"`); the same body can then be re-read while debugging.
- `gemini` CLI headless also needs `GEMINI_CLI_TRUST_WORKSPACE=true` or `--skip-trust`; irrelevant
  once the REST wrapper is used, but that is the first error you will hit.
- **Do not sit through a hanging client's internal retries.** The CLI's backoff loop burned minutes per attempt
  and the user asked why it was slow. Kill it, probe the same endpoint with `curl -sS --max-time 30` at the REST
  layer, and only then decide: if curl answers, the client is the problem; if curl 429s, the key/plan is.
- **dsh needs `DEEPSEEK_API_KEY` exported** (`MISSING_CREDENTIAL` otherwise). `handoff.sh` sources
  `/root/.hermes/.env` — do not re-export by hand.
- **A dsh `--patch` replaces the whole entry config.** Passing only `model:` breaks boot with
  `Missing services: agentDefaultModel`; the patch must include `provider: deepseek-official`.
- `handoff.sh` must resolve the order path to absolute **before** `cd $WORKDIR`, or `$(cat $ORDER)`
  fails silently; `route.sh` needs the same treatment before it hands off.
- **Build prompts in Python, not in shell.** Thai prompts plus `$(cat brief) $(cat digest)` inside a
  heredoc or `printf` produce `unexpected EOF while looking for matching '` and an unusable script.
  `bin/research.py` exists for that reason: it reads the files and shells out to `gemini.py` once.
- **Patch host files with a script, not an inline ssh heredoc.** `ssh root@172.17.0.1 'python3 - <<PY … PY'` breaks
  the moment the Python body contains a single quote (the outer quoted string ends early and bash runs the second
  half as commands). Write the patch/verify script to `/shared/bin/_*.py` with `write_file`, then
  `ssh … 'cd /root/hermes_shared && python3 bin/_*.py'`.
- **An approval guard can lock the agent out of the host it manages.** Every team script here runs over
  `ssh root@172.17.0.1`; a deny rule on `ssh` itself therefore removes the ability to deploy, patch cron or post to
  Discord, and the override env var sits in the gateway process the agent cannot restart or re-env. Block the
  destructive remote payload instead (`rm -rf`, `dd of=`, `mkfs`, `crontab -e|-r`, `systemctl stop`, `chmod 777`,
  redirects into `/etc`/`/root`) and leave read/run calls alone. Say this before enabling no-approval mode — the
  the user hears "faster" and does not see the lockout coming. Setup and verification live in the `hermes-agent` skill:
  `skill_view(name='hermes-agent', file_path='references/security-privacy.md')`.
- **`set -e` plus a validator that exits 1 kills the rest of the script.** A `python3 bin/check_header.py` FAIL inside
  a `set -e` block aborted the deploy steps queued behind it, so the file was never installed and nothing said so.
  Wrap expected-FAIL probes with `|| true`, or run validations last.
- **Gemini image models are not free** on a free API key: `429 ... free_tier_requests limit: 0` for
  `gemini-*-image`, `nano-banana-*`. Text models are free; images need billing enabled.
- Free tier sends content to Google for training — keep keys, customer data and private repos out
  of CODER prompts.
- **A model's self-reported name is not its identity.** Asked "who are you" on one shared order, Groq `openai/gpt-oss-120b` answered "ChatGPT", Gemini answered only "ผู้ช่วย AI" and `openrouter/free` landed on ERNIE Bot. Read the identity from `engine=` in the log / the model id in `.env`, never from the reply; report the mismatch as a model-persona property, not a team bug.
- **A sweep must survive one bad task.** `ThreadPoolExecutor.map()` re-raises the first task exception in the
  consumer, so a single grader bug kills the whole run *before* any file is written and the session is left with no
  evidence at all. Wrap the per-task body in `try/except` and return an error row, write results incrementally, and
  redirect a long sweep to a log (`nohup … > /tmp/sweep.log 2>&1`) so a silent death is visible instead of inferred.
- Only Kamin approves `git push`; one worktree per task, and two engines never share files.
- **Version-control `/root/hermes_shared` before a multi-file edit pass, and say what "clean" means.** A day of
  router/gate/roster edits is unrevertable without it: `git init` in the shared tree, a `.gitignore` that excludes
  runtime output (`logs/ tmp/ images/ bench/ __pycache__/ _archive/`, `growth/*.jsonl`, `growth/*.md`,
  `research/*.report.md`, `research/*.digest.md`, `out/`) and every credential (`*.env`, `google_token.json`,
  `google_client_secret.json`, `*.key`, `*.pem`), then a baseline commit — 436 files / 3.3 MB here. Verify
  `git ls-files | grep -iE '\.env|token|secret'` returns nothing **before** committing; a secret in the first commit is
  in the history forever. Commit each change set with its measured result in the message, and read `git status --short`
  honestly: empty output means the tree is clean, not that git is broken — when Kamin runs it and asks "why nothing
  happens", show him `git log --oneline` / `git show --stat HEAD` instead of re-running status.

## Prove an engine claim with one order and one canonical test

"Which model codes better?" is answered with a measurement, not a leaderboard quote:

1. Write ONE order asking for code plus tests, and require fenced blocks (first block = module,
   second = test) so output is parseable.
2. Run it through each engine: `bin/handoff.sh <engine> orders/<task>.md /tmp/ab_<engine>`.
3. Extract with `re.findall(r"```(?:python)?\n(.*?)```", text, re.S)` and write the blocks to files.
4. Score **every** engine against the SAME canonical test file written by you — not against the tests
   each model wrote for itself.
5. Report wall time, bytes of output (verbosity ≈ cost), pass/fail, and est. cost per run
   (chars/3.5 ≈ tokens) in one line per engine.

Reusable harness: `bin/fight_test.py` (parse edge cases, 12 checks), `bin/fight_test2.py` (money rounding,
10 checks, expected values computed in the harness from the spec with `Decimal`/`ROUND_HALF_UP`, never taken from
the model), `bin/fight_test3.py` (wildcard matcher + 2,000-char stress, 21 checks), `bin/fight_test4.py`
(TTLCache with injected clock + LRU + stats, 15 checks) and `bin/fight_test5.py` (multi-file package: reads
`# FILE: <path>` markers out of the fenced blocks, materialises them in a temp dir and runs a package suite,
9 checks). Each runs an order through `handoff.sh` per engine, extracts the fenced block containing the target
symbol, execs it, and appends a JSON row to `bench/fight*/results.jsonl`. Run them on the **host** over ssh
(`/root/hermes_shared/bin/...`): the sandbox has no `/root/.hermes/.env` and no `dsh`.
Verified run here: four engines on five test sets (12/12, 10/10, 21/21, 15/15, 9/9; 196+ checks) — every engine
that ran passed everything, so on tasks at these sizes the leaderboard decides nothing and the verdict has to
come from price, wall time and availability. Say that plainly instead of inventing a capability gap.

- **Extract the LONGEST complete fenced block containing the target symbol, never the first.** A reasoning
  engine drafts its answer several times inside one reply (dsh-pro emitted five `class TTLCache` blocks; the
  first was a truncated draft ending before `get`). First-block extraction scored a perfect answer 0/15 and
  would have shipped a false "the expensive model failed" claim. Same for an unterminated fence: if no block
  closes, the answer is truncated — check `code_chars` against `out_chars` before believing a failure.
- **Compute expected values inside the grader from the spec**, never from the model and never by hand —
  `Decimal` + `ROUND_HALF_UP` for money, a naive `*`/`?` matcher for wildcard globs. Python's `round()` is
  half-to-even, so a correct-looking money function that calls it fails the canonical test: that trap is the
  cheapest real separator available.
- **Budget the free tier per DAY, not per run.** Gemini 4 Hydrogen allows 20 `generateContent` requests/day;
  one four-engine sweep plus a report burns it and the next call answers `429 RESOURCE_EXHAUSTED ... retry in
  3h`. Run repeat batteries on Groq (free, no card, ~2 s/task) and keep Hydrogen for the tasks that need its
  ceiling. Report the quota wall as a finding about the stack, not as a model failure.
- **Make the answer a schema, not prose, when you intend to score it.** Multi-file tasks saturate the same way
  single-function tasks do, but the fix is not a harder bug in prose — require a JSON object
  (`{file, symbol, cause, fix}`) and grade the parsed fields. `bin/hard_test.py` does this: the level-3 task
  (3 files + a failing-test transcript, hidden cause = a mutable default extended on every call) separated the
  seats where levels 1–2 did not, and the log can quote *why* a seat failed (empty content, wrong file, wrong
  cause) instead of a judge's impression.
- **Include one stress case that punishes naive algorithms** (2,000-char input, 5 s budget). Short single-function
  tests saturate and rank nothing; the stress case is what proves an engine will not fall over on real input.
- **Verbosity is a cost multiplier, not a style detail.** One medium task cost V4 Pro 35,503 chars (five drafts)
  = $0.041 versus $0 (groq) and $0.0063 (dsh) for the same passing answer. Quote chars/task next to dollars/task.
- **A prompt above roughly 100 KB cannot travel as a shell argument.** `handoff.sh` builds the request with
  `"$(cat "$ORDER")"`, so both that exec and a `curl -d <json>` body die with `Argument list too long` (E2BIG
  per-argument limit) and the run returns in 0.0 s with empty output — indistinguishable from a model refusing
  the task. Write the JSON body to a file and post `curl -d @/tmp/body.json`, keeping the target under about
  25 KB of Thai text (~10k tokens), or split the job.
- **Reasoning models need output headroom on long contexts too.** `max_tokens: 400` against a 50k-token prompt
  returns exactly 400 completion tokens of thinking and no answer. Check `completion_tokens == max_tokens`
  before scoring a zero as a capability result; 1500 tokens finished the same job in under 6 s.
- **Thai runs ~1.5–2 characters per token, not 3.5.** 106 KB of Thai filler measured 51.6k prompt tokens, so a
  `/3.5` estimate halves the real cost of every Thai-heavy job. Use `/1.7` for Thai prompts when quoting money
  to Kamin, and prefer the provider's own `usage.prompt_tokens` whenever the response carries it.
- **Grade a JSON answer by the array that parses, not by the first bracket.** `re.search(r"\[.*?\]")` locks onto a
  citation like `[1]` and reports a parse failure on a fully correct answer. Collect every bracket group, try
  `json.loads` on each, and keep the one whose length matches the question count.
- **Long-context and reasoning-mode runs measured here:** 12 checkable reasoning questions → groq 12/12 ($0,
  2.8 s), dsh 12/12, dsh-pro 12/12 at 7.6× the cost; 3 questions buried under ~50k tokens of distractors → 3/3 on
  both DeepSeek models. Thinking mode and long context changed nothing at these sizes, and three separate plumbing
  bugs (arg ceiling, token cap, bracket regex) were what looked like model failures. Report the harness cause
  explicitly instead of a capability verdict.

- **Read `.env` last-match-wins, the way the shell does.** A helper that returns the FIRST `GROQ_MODEL=` line
  silently sends another provider's model id, the engine answers `model_not_found`, and the row looks like a
  capability (or role-prompt) verdict. Quote the model id out of the error text before believing a differential.
- **Give every concurrent call its own request-body file.** A threaded sweep that writes one `/tmp/body.json` lets
  one call overwrite another mid-flight: Groq received `openrouter/free` and failed while its sibling on the same
  prompt succeeded. Derive the filename from URL + model + prompt, never a fixed path.
- **Coerce engine output to a string before parsing.** `content: null` (reasoning truncation) or a curl timeout
  returns `None` and kills the whole sweep with `AttributeError` after the first engine — `(out or "")` plus an
  "engine did not answer" marker keeps the remaining rows measurable and the log honest.
- **Cut the handoff tail before grading any number.** `handoff.sh` appends `--- exit=0 log=/…/<slug>.<stamp>.log`
  and that path is full of digits, so a "last number in the reply" grader scores the timestamp instead of the answer
  and reports a capable seat as 0/1. Truncate at `--- exit=` and drop `[llm-…]` lines before parsing numbers or JSON.
- **A lost background wrapper is not a dead sweep.** `nohup` on the host keeps the sweep alive after the ssh wrapper
  dies, so check `ps -eo pid,etime,cmd | grep "python3 bin/<sweep>"` and the newest `logs/<sweep>_*.json` before
  relaunching — two concurrent sweeps split the sample, burn quota and make every comparison untrustworthy.
- **Never score an error payload as an answer.** Substring graders match `0`, `zero`, `ว่าง` inside a 429 JSON,
  a curl timeout line, or the reasoning preamble and report a false pass. Require the reply to parse as an answer,
  strip the `dsh: reasoning:` block and ANSI codes, and print quota/timeout rows as "not measured", never ❌.
- **A role/persona prompt is a style lever, not an accuracy lever.** One bug-finding task across groq, dsh,
  dsh-pro and gemini: hit rate identical with and without the persona, reply length up 19%–136%, format steadier.
  Quote the extra characters as the cost of the role; do not sell personas as accuracy. Reruns live in
  `bin/role_vs_norole.py` and `bin/persona_ab_test*.py` on the host.

General harness ships as `scripts/engine_battle.py` (order + grader module + engine list → pass/fail, wall
seconds, chars, est. cost, JSONL row). Site copies with fixed task sets live as `bin/fight_test*.py`.
Multi-turn / stateful tests (memory across steps) cannot go through `handoff.sh` — design, grading and the
rate-limit accounting rules live in `references/stateful-agentic-testing.md`.

Say plainly that Claude/Codex cannot be run without their key, so their side of any comparison is
benchmark-sourced, not measured. Users accept a labelled gap; they do not accept a blended number.
- **Make the gap closeable in one paste instead of stalling on the missing key.** Run your own side to completion
  first (wall time, chars, sections covered, fabricated numbers, real citations), then write the rival's prompt as ONE
  file — the identical task text plus the identical source material plus the required output shape, with web search
  turned off — and tell the user where it is (`/root/hermes_shared/tests/<model>_prompt.md`, ~29k chars for an 8k-token
  digest) so they can paste it into the app on their own subscription. Score both files with
  `scripts/score_cmp.py <answer> --digest <source>`: sections present, numbers absent from the source, and URLs that
  actually appear in it. Add the vendor's own price per MTok as the cost row and label their quality as pending until
  the paste comes back. Normalise URLs before comparing — a digested link arrives wrapped in `",` and a naive set
  intersection then scores a fully cited answer as `0/10 real citations`, which reads as fabrication and is really a
  quoting artefact.
- **Portable gates ship with this skill:** `scripts/gate_text.py` (degenerate-output detector — foreign glyphs,
  n-gram repetition, control chars, too-short, low letter share) and `scripts/score_cmp.py` (two-sided answer scoring).
  Run the shipped file rather than retyping the regexes; a half-copied character range is how a Korean word got past an
  earlier CJK-only check.

For the standing comparison method, the sources that publish price-per-task, and the budget weights to
score a stack against subscriptions, see `references/model-value-analysis.md`.

## Reporting standard: "worth my money", not "we beat X"

Kamin explicitly closed the "which AI is smarter" line: the stack gets judged on delivered work, real cost
and rework rate over 1-2 months, not on winning a one-shot benchmark. So when he asks for "the result",
lead with money and delivered work and never headline "เราชนะ AI" — he reads that as proving superiority
instead of value.

Standing artifacts on the host (already installed, verify rather than rebuild):

| File | What it does | Schedule |
|---|---|---|
| `PLAN_60D.md` | metrics M1-M6 (cost, work delivered, rework %, availability, repair time, $/task) + day-60 pass rule | — |
| `bin/daily_battery.sh` | all five test sets on **Groq** (free), appends `bench/daily.log` + `bench/daily/<date>.jsonl` | cron `0 19 * * *` UTC = 02:00 ICT |
| `bin/weekly_summary.py` | aggregates the daily JSONL and b2b logs into `bench/weekly/ledger.md`; no LLM call, $0 | cron `30 19 * * 0` UTC = Mon 02:30 ICT |

Report shape for these: cost this period, checks passed, rework/failure count, cost per task, then the single
thing that would flip the verdict. Quote a 100% L1-L3 pass rate as a *floor*, never as a win — on tasks that
size every engine passes, so pass rate proves reliability at small scale and nothing about intelligence.
- **When he asks what changed after a system edit, answer before/after per component, not a narrative.** He asks in
  that shape repeatedly ("what result", "why we lost", "before vs now", "what happens when we fired them", "how much
  %"): bottom line in one line · one `before → now` row per engine/seat with the measured number · the risk you accepted ·
  what is still unmeasured. Cite the mechanism at code level (the prompt line, the guard's `exit` code, the ledger
  column) — a code reference reads as proof, a description reads as opinion — and say plainly when the numbers are
  from the old benchmark rather than from work done after the change.
- **Compute every percentage with a tool and split the table into measured vs pending.** He follows the same drill
  down (result → why → before/now → how much %), so keep one percentage per claim, derived in Python
  (`(a-b)/a`), and label the block: *measured* (bulk time −91.6%, chain −62.0%, critic −94.8%, engines in chain −42.9%)
  vs *not yet attributable* (an M3 drop with 0 real jobs after the change). A percentage backed by three post-change
  jobs gets the word "anecdote", not "improvement" — he accepts a labelled gap and rejects a blended number.

- Keep the free-tier wall and outages framed as properties of the stack (quota/day, 503 spikes), not as model
  failures; that is what M4 (availability) is measuring.
- **Read what a credit covers before calling a provider free.** Sandbox/GPU credits are not inference tokens: a
  "$100 free credits" page described credits applied to *sandbox usage first*, so the same vendor's chat API is still
  pay-per-token. Check the sentence after the number. Same for aggregators — a blog claimed the vendor gives
  $0.10/month on a free account while the vendor's own pricing page said free = **no credits**; the vendor page wins
  and the contradiction gets reported, not smoothed over.
- **Correct the user's spend premise with the ledger, in one line.** When Kamin quotes a cost ("DeepSeek ~$8/month,
  not worth it") pull the measured number from `growth/ledger.jsonl` and the month's real spend and state it once
  (~$0.16 in the same period), then offer the free-only mode — do not argue the premise abstractly and do not repeat
  it after he has read the number.
- Do not add new capability work during a measurement window — changing the engine mid-window destroys the
  comparison, which is the whole point of the 60-day plan.

## Keys and secrets

- Append-if-missing into `/root/.hermes/.env` (`grep -q '^KEY=' || printf …`); never rewrite the file.
- Replace keys with `***` before echoing any tool output back to chat, and never re-print a key in a
  summary or a file path.
- When the user pastes keys into a group thread, say once that they are exposed and should be
  regenerated, then continue — repeating the warning every turn reads as nagging.
- Free tiers train on the user's content: keep private repos, client data and keys out of CODER prompts.

## Publish the team docs to a Discord channel

Caption + attachments through the REST API, the 2,000-char caption limit, the 10-attachment cap, read-back after each
POST and the pin-permission code all live in `references/discord-publishing.md`. The three rules worth repeating here:
write the files before posting, read every message back as you post it (long publishes run out of iterations before a
final sweep), and regenerate rosters from live state instead of memory.

## Answering "what level am I on?"

He tracks progress against a 7-level AI-usage ladder and asks to be re-scored after every capability is
added. Answer with evidence per rung (artifact, connected account, run log), name the highest fully
satisfied level, list what is blocking the next one — and do not treat bot-to-bot (L7) as the goal; it
multiplies token spend and can loop. Mapping, current gaps and the answering procedure live in
`references/capability-ladder.md`.

## Delivery gate: run the checker before any copy or report ships

Copy, posts, marketing text and cited reports leave through one deterministic gate — no LLM call, $0:

```bash
python3 /root/hermes_shared/bin/check_output.py "<ข้อความ>" --nums <numbers allowed>
# last line PASS or FAIL; exit 0/1
```

It flags the four failures this team actually produced: foreign-script glyphs inside Thai (CJK/Cyrillic/Polish),
comparative superlatives (ที่สุด / ดีกว่า / เร็วขึ้น / การันตี / 100% / คุ้มค่า), fabricated testimonials
(ผมเคย / ลูกค้าของเรา / หลายคนบอก), and any number outside the whitelist. Text comes from argv, `--file <path>`, or
piped stdin (`--file -`) — use the file form for long reports so the text never has to travel as a shell argument.
A portable copy ships as `scripts/check_output.py`. Wire it in as a hard gate — if it prints FAIL, fix the text and
re-run; never ship and mention it afterwards.

- **Run the gate on your own outgoing text, every time.** Twice in one session the agent shipped a caption
  containing a Korean word and then a Cyrillic one — the exact class the gate exists for — because it ran the
  checker on the worker's artifact and not on its own message. Gate before every send, not after a complaint.
- **Cover the scripts that actually leak.** The foreign-glyph range must include Hangul (`\u1100-\u11ff`,
  `\u3130-\u318f`, `\uac00-\ud7af`), kana (`\u3040-\u30ff`), Arabic, Hebrew, Armenian, Cyrillic and Polish
  diacritics together with CJK — a Korean word slipped through an earlier CJK-only range and the gate said PASS.
- **The shipped checker has no `--metrics` flag — gate a stripped copy instead.** `bin/check_output.py` exposes only
  `--nums LIST` (repeatable; `action="append"`) and `--file PATH`, and its number rule is
  `(?<![\d.])\d+(?:[.,]\d+)*(?![\d.])`, so a cited report legitimately FAILs on years, `PMC`/`DOI` digits inside
  URLs, and section numerals `1) … 6)`. Do not hand-skip the gate and do not trust a whitelist built from a
  different pattern — regenerate the tokens with the checker's own regex or, simpler, gate a temp copy with URLs
  removed (`re.sub(r"https?://\S+", "", text)`) and list numerals stripped, so the glyph / superlative / testimonial
  rules still run. Then say in the report note that the number rule was not applied, instead of claiming PASS.
- **Canonicalise numbers before comparing.** Splitting the whitelist on every comma turns `--nums 20,1,990` into
  `{1, 990}` and makes clean copy fail while a wrong number passes. Match thousands groups
  (`\d+(?:,\d{3})*`) and compare comma-stripped values.
- **Pass one `--nums` flag per number, never one comma-joined list.** `allowed_numbers()` re-parses the joined string
  with a thousands-group regex, so `"1000,200"` becomes the single token `1000200` and every 3-digit entry after it
  silently drops out of the whitelist — a file whose numbers are all listed still FAILs. `bin/_gate.py <file>`
  (written for this) canonicalises with the checker's own regex and passes each token separately; use it for reports
  and prompt specs where the number rule is noise but the glyph/superlative/testimonial rules still matter.
- **A space-separated list in ONE `--nums` arg survives, and turns the gate into a fabrication detector.** The parser
  joins its values with spaces and then splits on commas only, so `--nums "$(tr ',' ' ' < allowed.txt)"` keeps every
  token, while the same values comma-joined collapse. Build `allowed.txt` from the **digest** with the checker's own
  regex (`\d+(?:,\d{3})*(?:\.\d+)?`, strip trailing `.0`), add a bare `0` when the copy says "free ($0)", and gate the
  finished report against it: every digit the writer invented comes back as `number not allowed`, so the digit-by-digit
  diff against the digest gets done mechanically instead of by eye. The script lives at `/shared/bin/check_output.py`
  too — running the gate sandbox-side is the same check without an ssh round-trip.
- **Do not write the banned words inside the ban list.** A prompt line like `ห้ามใช้คำว่า ที่สุด / ดีกว่า / การันตี`
  trips the gate on the instruction itself, and three rounds were spent re-gating a document whose only offence was
  quoting the rule. Phrase prohibitions descriptively ("คำที่บอกว่าเหนือกว่า เร็วกว่าเดิม รับรองผลได้") and grep the
  file for the flagged patterns before re-running.
- **Keep the banned words out of the BRIEF and digest, not just the final copy.** `research.py` reuses the brief's own
  section headings, so a brief line written as "คำถาม 3 (AI ที่ถูกที่สุดทำได้แค่ไหน)" comes back verbatim in the report
  and FAILs on a word the user himself used. Rewrite his question neutrally in the brief ("ได้ราคาต่ำแคไหน"), keep the
  same neutral wording in the chat summary, and gate both files — the report and your own message — before sending.
- **A pass-rate written as `100%` trips the gate, and so does a date-stamped filename in your own message.** The
  comparative filter includes `100%`, so `gate จับได้ 100%` FAILs a clean status update — write `5 จาก 5` / `ทุกใบที่
  ทดสอบ` instead. Likewise quoting `logs/seat_ab5_20261115-070556.md` injects `20261115` as an unwhitelisted number:
  refer to the newest file by a date-free name (`logs/seat_ab5_*.md`) in chat and keep the full path for the tool call.
  Numbers you add yourself — thresholds, scores, millisecond timings — must go into `--nums` too, or the gate fails on
  the report of your own measurement.
- **A seat's "I tested it, all cases pass" is not evidence.** A worker shipped a checker whose own report claimed
  every case passed while the clean-text case FAILed. Run the artifact yourself against fixed cases (at minimum one
  must-PASS and one must-FAIL per rule), and put "attach the test transcript" into the next order's `DONE`.
- **Header-specified work is structurally right on the first pass and still often wrong on behaviour.** The first
  real header job produced a 76-line script with the right CLI, output contract and exit codes, and still needed one
  rework. Log that ratio (rework 1/1) rather than reporting "done" — it is the M2 rework metric the 60-day plan
  measures. `bin/order_log.py add --slug <slug> --seat <SEAT> --engine <engine> --attempts N --tests x/y [--note]`
  appends to `growth/ledger.jsonl` and rewrites `growth/ledger.md` with the live M3 rate and its PASS / WARN / FAIL
  verdict (≤10% pass, >25% fail); `report --days 30` reprints it. Log every shipped order, or M3 stays anecdotal.

### Harness CLIs — who plans, who codes, who batches

Agent Ka acts as **secretary** (ORDER → dispatch → review → gate → report); planning goes to **dsh**, repo edits to
**Pi**, multi-step/batch to **Ness**, each inside an existing seat so the roster stays at 11. Install, wrappers and
proof-by-401: `references/coding-agent-clis.md`.

### Hiring a new engine (Kamin's HR gate)

When Kamin asks which free/cheapest model to "hire", answer as HR with three questions per candidate —
not a price list:

1. **Storage** — API models cost no local disk (logs only); self-hosted weights cost GB. Qwen3 8B = 5.2 GB,
   30B+ = 19–142 GB against ~16 GB free on this VPS ⇒ self-hosting is out, hire API only. Answer "can you use
   Ollama?" from measured hardware, not from preference: this VPS reports **1 vCPU, 1 GB RAM, no GPU**
   (`nproc` / `free -g` / `command -v nvidia-smi`), so even `qwen3:1.7b` (1.4 GB of weights) does not fit and
   CPU-only inference would take minutes per reply — quote the four numbers and recommend staying on free APIs.
2. **Can it bankrupt us** — a provider that never asks for a card cannot overspend: at the cap you get an
   error, not an invoice. The real risk is the **cap moving** (Cerebras' free tier became a $5 trial needing a
   card; GitHub Models was retired 30 Jul 2026; Groq dropped Llama from the free plan). Mitigation: keep **≥3 free
   providers** so one change does not take the stack down.
3. **What job** — every hire must name the work it takes over (redundancy for Groq, a third vendor, image jobs).
   "It's free" is not a job description.

Kamin states the pass/fail line himself, so quote it back as the acceptance criteria: **it must make the team better,
not drag it down** (compare against the failure modes that got engines fired — empty replies, rework on every job, a
10× slower round for the same result) · **it must be faster** (a benchmarked number, never a claim) · **it must be
the cheapest usable option** (the free allowance in the unit the tier actually meters). Deliver a hire in three
artifacts, in this order: a gated ORDER that restates those rules as acceptance criteria (`dispatch_gate.py` PASS) →
a candidate table with numbers per provider → a contract carrying a **probation with thresholds and an auto-swap to
the backup when it fails**, so a bad hire exits without waiting for a second approval. A worked seat, its candidate
table and the request shapes: `references/deep-research-seat.md`.
- **Make the firing decision a script, not a judgement.** When he says "test them all and fire whoever is slower", the deliverable is an arbiter that runs the bench, applies the thresholds per candidate and prints HIRED/FIRED with the numbers, writing `HR/HIRE_RESULTS_<stamp>.md` — `bin/deep_research_hire.py` is the shape (key present → bench → `ok` on every question ⇒ HIRED, any miss ⇒ FIRED; no key ⇒ "cannot decide", never a guessed row). Then apply the verdict in the same turn: rewrite the routed chain, append the reason to the fire list, update the seat card and `order_log.py`. A verdict he has to re-derive from prose is a verdict he re-asks for.
- **A trial that needs a credential stops at the key — it never becomes a reason to invent rows.** Wire the adapter,
  prove reachability with unauthenticated probes (`400` accepts requests · `401` needs a key · `402` needs credits),
  then state plainly which rows are unmeasured and which env vars the user must add. A bench that skips providers with
a reason is an honest state; a bench table of numbers nobody ran is a fabrication.
- **When he names a channel as `<#id>`, the deliverable is a message in that channel.** Gate the text first, send it,
  and quote the returned message id in the chat reply as proof of delivery instead of saying "posted".
- **Time a provider from submit to final answer, and probe the endpoint the plan actually includes.** Linkup
  `/research` and Tavily `/research` both return a task id before any answer exists, so timing that first response
  against a synchronous provider's full answer decides the hire backwards. A free plan can also gate one endpoint
  while its credit counters look untouched — Tavily reported `plan_usage 0 / plan_limit 1000`, answered `/search` 200
  and refused `/research` with "exceeds your plan's set usage limit" — so call the exact endpoint you intend to use.
- **Score each candidate on what it returns.** Exa answers with ranked `results[]` and no `answer` field while
  Tavily/Linkup return an answer string; one "answer length" metric marks Exa failed for having a different shape.
  Count citations from the URL set and depth from returned page text, then compare like with like before firing
  anyone.

Deliver the answer as `HIRING_LIST.md` in four buckets — **จ้างแล้ว (with the measured family scores) · รอคีย์ ·
จ้างแบบจำกัดบทบาท · ปฏิเสธพร้อมเหตุผล** — every row carrying free/paid status and the one next action ("send the
key", "sign up free, no card", "not an API engine"). Kamin reads that table and either sends a key or moves on; a
prose recommendation gets re-asked. When a candidate is fired or a key arrives, update the same file and log it with
`order_log.py` — a hiring list that still shows a fired model is how it gets re-added later.

2026 landscape from the research pass (`research/cheap-models.report.md`, 7 sources): free without a card = Gemini
(~20 `generateContent`/day), Groq (30 RPM / 1,000 RPD / 200k TPD per model), OpenRouter `:free` (20 RPM / 50 RPD;
1,000 RPD after a one-off $10 top-up), Cloudflare Workers AI (10,000 Neurons/day, error-not-bill — already have
`CF_ACCOUNT_ID`/`CF_API_TOKEN` for images) and Z.ai GLM-4.7-Flash. **Mistral is no longer free for API use** — from
about 2026-11-05 the Free plan covers Vibe/Studio only and creating keys or calling the API needs billing
activation (`docs.mistral.ai/admin/billing-usage/usage-limits`), so do not let Kamin sign up on the strength of an
older "$10/month free" page; say the correction out loud because an earlier report of ours called it free. A later
market scan re-listed the same vendor as "free tier" from its Agents-API page — when two of our own documents disagree,
the billing/limits page is the authority and a marketing page does not override it; put "verify before signup" in the
row rather than sending Kamin to a tier that cannot create keys. **Reject:** Cohere trial and NVIDIA NIM (licence
forbids production), Cerebras (trial needs a card), GitHub Models (retired). Two secondary sources disagreed on
SambaNova and HuggingFace — verify a "free" claim on the provider's own pricing page before quoting it. Follow-up
deep check (`research/pending-vendors.report.md`): **SambaNova left the free list (23 Sep 2026 — console forces a
payment method before the first request) ⇒ reject**, **HuggingFace Inference Providers is not free at any usable tier** — a free account gets no credits and PRO buys $2
of monthly compute credits, so reject on value (`huggingface.co/docs/inference-providers/pricing`); **OpenCode Zen's
free chat models only run inside the OpenCode client and its console asks for billing details ⇒ not an API engine**;
**Novita AI's free tier is sandbox compute only** (5 concurrent sandboxes, 2 vCPU / 4 GiB, 1 h sessions, $100 promo
credits applied to sandbox usage, no card) ⇒ usable as a free code-runner, never as an inference seat; and
**Z.ai GLM-4.7-Flash is genuinely free with no card** (~15 req/min,
200K context, agentic-coding claims in its own docs, OpenAI-compatible endpoint plus an Anthropic one for Claude
Code, and the docs state prompts are not used for training) — accept it for a coding fallback once Kamin supplies
the key; never invent a key on his behalf.
Cheapest paid when free is not enough: quote the vendor's page and a per-task cost, e.g. Ling 3.0 Tiny $0.045 /
1M output tokens (Nov 2026) — never a subscription, never without a measured task to justify it. The full
discovery-and-verification procedure, the provider status table and the "what does the credit actually cover"
pitfalls live in `references/free-engine-vetting.md`.

## Verify before reporting

```bash
/root/hermes_shared/bin/team.sh                                       # roster + live status
DRY_RUN=1 /root/hermes_shared/bin/route.sh orders/x.md /workspace     # routing without spend
```
Smoke test any engine change with `orders/_ok.md` containing `Reply with exactly: OK`, then delete
both the order and its log.
