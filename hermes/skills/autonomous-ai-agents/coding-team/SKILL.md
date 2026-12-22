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
Truncation bin/textcut.py: references/text-truncation.md; queue: references/agentka-queue-and-time.md
Delegating frontend/script work to Google Antigravity CLI (`agy`, headless, Google-account quota):
`references/antigravity-agy.md`.
Stack manual builder (JSON+YAML round-trip): `references/system-manual.md`.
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

**Mode rule (his words, standing).** Ordinary chat is solo — answer directly, no squad, no ORDER, no engine call.
Only an explicit `call team` / `team research` / `team coding` starts the squad; the deliverable is then an
artifact: an ORDER that clears `bin/preflight.py`, a gated output file, a ledger row and its numbers. A chat-only
reply to "call team" is a failed run; if the request is broad, do one measurable piece instead of asking which.

## TEAM RESEARCH (second squad)
Full details: `references/team-details.md`.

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
(Moved to `references/team-details.md` — read that file for the full TEAM CODING (Kamin's VPS) reference.)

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
Full details: `references/hard-won-rules.md`.

## Prove an engine claim with one order and one canonical test
Full details: `references/team-details.md`.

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
Full details: `references/team-details.md`.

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
