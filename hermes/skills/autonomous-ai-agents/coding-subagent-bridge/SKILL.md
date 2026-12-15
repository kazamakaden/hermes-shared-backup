---
name: coding-subagent-bridge
description: "Use when a coordinator hands coding to a CLI sub-agent."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [orchestration, coding-agent, dsh, deepseek, subagent, cost, verification]
    related_skills: [claude-code, host-hermes-bridge, codex]
---

# Coding Sub-agent Bridge

Split the work: the Hermes session stays the **coordinator** (chat, memory, scheduling, decisions), and a headless coding-agent CLI does the **bulk editing** in its own context. One wrapper, two engines.

Why split: a long edit-run-fix loop floods the coordinator's context and burns its tokens on file bodies it never needs again; the engine re-reads cheaply in a fresh session. The coordinator keeps the transcript short and still verifies the outcome.

## Environment constraints (verified, do not re-litigate)

Do not burn turns rediscovering these; they cost a probe each time:

- **`dsh` is not in this container.** `command -v dsh` fails locally. It lives on the VPS host at
  `/usr/bin/dsh` (symlink into `/usr/lib/node_modules/@deepseek-ai`, v0.2.2-rc.1).
- **Engines are per-box, not per-assumption.** `claude`, `codex`, `gemini` and `aider` are absent here; `dsh` lives on the host; `pi` and `ness` install into the container in ~20 s each (see `references/pi-ness-engines.md`). Probe `command -v pi ness dsh` each session instead of trusting a stale inventory — and never write "X does not work" into a report when the real finding is "X is not installed yet".
- **No bind mounts can be added from inside.** `-v /usr/bin/dsh:...` cannot work: the binary is a
  symlink, `/etc/dsh` does not exist (config is `~/.dsh`), and `-v` is a container-creation flag —
  applying it restarts the container and kills the session. Stop proposing mounts; use SSH.
- **`/root/.hermes/skills` is read-only inside the container.** Skills change only through
  `skill_manage`; `cp` into the skills tree always fails.
- **`/shared` ⇄ host `/root/hermes_shared`** is the only two-way corridor. `/tmp` is tmpfs and
  invisible to the host. `/root` is writable here but maps to the sandbox home, not host `/root`.

Use `scripts/run_dsh.py` for the hop — it maps the path, quotes the task, enforces
`--timeout`, and refuses to return garbage when the SSH hop or the wrapper fails:

```bash
python3 scripts/run_dsh.py --dir /shared/<job> --label <name> --timeout 600 \
  "Implement X so tests/test_y.py passes. Do not modify the tests."
```

Exit codes: `0` wrapper ok, `1` engine failed, `2` usage, `3` ssh/workdir problem,
`4` unparseable summary, `124` local timeout — read `/shared/coder-logs/` instead of
resubmitting. Full I/O contract: `references/wrapper-contract.md`.

## When to use

- Multi-file implementation, refactor, or a test-fixing loop that would otherwise eat many coordinator turns.
- Work that can be defined by a directory + a task string + a pass/fail signal (tests, build, lint).
- You want a measured cost per delegated job instead of an estimate.

Keep it local (do it yourself) for one-file edits, quick greps, and anything whose value is the reasoning rather than the typing.

## Decide whether to build at all

Before delegating a build — and before writing an order for the user's own harness — inventory the box and price the alternative:

```bash
docker ps --format '{{.Names}}\t{{.Image}}\t{{.Ports}}'; ss -tlnp; command -v glances netdata cockpit
docker images --format '{{.Repository}}:{{.Tag}}\t{{.Size}}'; df -h /
```

- A purpose-built tool already installed beats a custom plugin on cost, safety and upkeep every time. Container management is what Portainer does; host CPU/RAM/disk graphs are what `glances`/`netdata` do. Neither needs a plugin, an agent run, or review.
- Price the build out loud before starting: engine time + gate review + maintenance + the token bill, against one SSH tunnel and one systemd unit. This user abandons over-engineered paths the moment the price is visible ("too long", "wastes too many tokens") — so lead with the cheap option and the tunnel command, and let him choose. Writing the order first and mentioning the alternative afterwards wastes the run you already paid for.
- Split a vague ask before solving it: "a realtime dashboard like phpMyAdmin that can delete data" is two requests — an admin UI over existing data (already installed, probably) and host metrics (a monitoring daemon). Scope to the one he means; do not build both on spec.
- Build custom only when the gap is real: the data has no existing UI, it must live inside the harness's own window, or the user explicitly wants the artifact.

## Architecture

- **Coordinator** — the Hermes session: holds memory, talks to the user, chooses tasks, verifies, reports.
- **Bridge** — `/usr/local/bin/hermes-coder` on the host: runs the engine, times it, measures spend, writes JSON logs.
- **Engine** — `dsh` (DeepSeek Harness, default, cheap) or `claude` (Claude Code, `--engine claude`).

A sandboxed session reaches the bridge over SSH; `host-hermes-bridge` has the topology and key.

## Procedure

1. **Prepare a workdir the coordinator can inspect.** It must live under the shared mount, or verification is impossible:
   - container `/shared/...` = host `/root/hermes_shared/...`
   - Put the task's starting files (spec, tests) there before delegating.
2. **Write the pass/fail signal yourself, and add a second gate the suite cannot fake.** A test file the engine must satisfy beats a prose spec; it makes "done" checkable and blocks self-congratulation. Freeze it: tell the engine not to modify the tests, and **snapshot the suite to `/tmp` before delegating** (`cp -r tests /tmp/pre_tests`) so a later `diff -rq tests /tmp/pre_tests` proves it was not weakened. Then write a checker script as the second signal, because a green suite cannot distinguish real work from a no-op or a test-shaped special case:
   - refactor task → assert the symbol is defined exactly once, inside the new shared module, and that every old module imports it (`check_structure.py`);
   - bug task → assert the offending construct is gone from the source/signature (`check_root_cause.py`), so a call-site patch that hides the symptom fails.
   Name both commands in the task text as the success condition, and validate the gates before spending anything: the starting code must fail the gate, your reference fix must pass suite + gate.
3. **Check the budget before a big run.** Small jobs cost cents; a run that loops can cost dollars.
   ```bash
   curl -s -H "Authorization: Bearer $DEEPSEEK_API_KEY" https://api.deepseek.com/user/balance
   ```
4. **Delegate one task per call** (task text is the last argument, quoted):
   ```bash
   ssh -o BatchMode=yes root@<host> '/usr/local/bin/hermes-coder --engine dsh \
     --dir /root/hermes_shared/<job> --timeout 600 --label <name> \
     "Implement X so every test in test_y.py passes. Do not modify the tests. Run pytest until green."'
   ```
5. **Verify before believing it.** Run the suite yourself in the coordinator's own filesystem, run the second gate, `diff` the tests against the pre-run snapshot, and mutation-check once (break the implementation, confirm a test goes red). Then record it: `python3 /shared/bin/coder-digest.py --mark-verified <label> --note "pytest N passed, gate OK"`. "N passed" from the engine is a claim; the digest trusts only runs carrying a `.verified.json` sibling.
6. **Report**: what changed, measured spend, what you re-ran, what is still open.

## The wrapper contract

Flags: `--engine dsh|claude`, `--dir DIR` (required), `--timeout SEC` (default 900, hard kill), `--label NAME`, `--allowed "Read,Edit"` and `--max-budget USD` (claude only).

It prints one JSON line and also writes two files under `/root/hermes_shared/coder-logs/` (container `/shared/coder-logs/`): `<ts>-<label>.out.json` (raw engine output) and `<ts>-<label>.summary.json`.

Fields: `ok`, `engine`, `exit_code`, `duration_sec`, `timeout_sec`, `spend_usd`, `spend_cny` (balance delta), `dirty_before` (git status before the run), `log`, `output_tail`.

If the bridge is ever missing, the authoring copy lives at `/root/hermes-coder` inside the sandbox; deploy with `scp /root/hermes-coder root@<host>:/usr/local/bin/hermes-coder` then `chmod +x` over SSH.

**What the wrapper deliberately does not expose.** `dsh` itself has `--session-id` (adopt a persisted
session), `--json` (newline-delimited run events), `--permission-mode`, `--approval-policy`, and
`--add-dir`; the wrapper plumbs none of them. That is the right default — one bounded job per call.
When a job genuinely needs session continuity or streamed events, call `dsh headless` directly over
the same SSH hop and accept that you lose the timeout/spend/`dirty_before` accounting.

## Verification log and the daily digest

`scripts/coder-digest.py` (deploy to `/shared/bin/coder-digest.py`, host path `/root/hermes_shared/bin/coder-digest.py`) reads every `<ts>-<label>.summary.json` under `coder-logs/` and prints a short Thai report: job count, spend per currency, failures, and — the point of it — runs that report `ok=true` but carry no `.verified.json`, i.e. nobody re-ran the signal.

- Mark a run verified only after you personally re-ran suite + gate: `--mark-verified <label> --note "<what you ran>"`.
- Runs made before the summary file existed have only `.out.json` and are invisible to the digest; "0 jobs" does not mean "no work".
- Schedule it with `cronjob_manage`: daily at a fixed local hour, `deliver=origin`, `enabled_toolsets: ["terminal"]` (one cheap turn a day, no web/browser overhead). The prompt must carry the exact command, the fallback path for when `/shared` is absent (`/root/hermes_shared/bin/...`), the instruction to post stdout verbatim, and "if it fails, report the error — never invent numbers". A digest that guesses is worse than a silent one.
- It exits 0 with a one-line "nothing delegated" message when the log dir is empty, so it is safe to schedule on a quiet day. Never let a digest line stand in for the test run: the marker records your own check, it does not replace it.

## Choosing the engine

| Situation | Engine | Reason |
|---|---|---|
| Routine implementation, test green-up, batch jobs | `dsh` | ~8-16x cheaper per equivalent token; solved a 26-test module on the first round |
| Hard design/debug, big cross-file refactor, second opinion | `claude` | Fewer wrong turns on long-horizon work; pass `--max-budget-usd` |
| Both available | `dsh` first, escalate to `claude` only if dsh fails the signal twice | Pay for the strong model only where it changes the outcome |
| Code-heavy single task, budget near zero | `gemini` (Gemini CLI) | Free daily request quota; stronger coding-board scores than `deepseek-flash` (see `references/gemini-cli-engine.md`) |

Keep the cost comparison honest: quote measured spend for the run you did, and label any "what the other model would have cost" as a projection from token counts, not a measurement.

## Routing across three engines

Once more than one engine exists, the choice belongs in the **order file**, not in the caller's
memory. Two thin scripts do it (host copies at `/root/hermes_shared/bin/`, mirrored under `/shared/bin/`):

- `handoff.sh <gemini|dsh> <order.md> [workdir]` — sources `/root/.hermes/.env`, runs the engine under
  `timeout` (900 s gemini / 600 s dsh), tees to `logs/<slug>.<engine>.<ts>.log`, and prints the exit code.
- `route.sh <order.md> [workdir]` — reads the header, picks the engine, and calls `handoff.sh`:

```
engine: auto      # auto | gemini | dsh | dsh-pro
kind: code        # code -> gemini | bulk -> dsh | deep -> dsh-pro
```

- `dsh-pro` = the same headless profile plus a `--patch` overlay that swaps the model to
  `deepseek-v4-pro`, routed by `kind: deep` (design, architecture, deep review). Overlay file and the
  config-clobber trap: `references/deepseek-harness.md`.
- `DRY_RUN=1` prints the chosen engine without spending anything; `NO_FALLBACK=1` makes a missing
`gemini` a hard exit 3 instead of quietly rerouting to `dsh`. Keep the fallback on by default — a
routing decision should never turn into "no work done because one engine was absent".

- In environments where the vendor CLI's streaming path stalls, point the `gemini` engine at a thin
  REST wrapper (`bin/gemini.py`) rather than the CLI binary. The router contract is unchanged — only
  `handoff.sh`'s one command line — and every later order uses the working transport.
- Budget the probes: a diagnostic attempt gets 30-60 s, and two failures on one engine means switching
  transport or engine, never a third retry. Long serial retries read to the user as a stuck agent, and
  he will interrupt mid-run.

Verify the router with three checks before trusting it: dry-run on a `kind: code` order (gemini),
dry-run on `kind: bulk` (dsh), and one real run through the fallback path. The smoke order can be a
single line — `Reply with exactly: OK` — so a false pass and a real pass are visually unmistakable.

When the user asks "engine A vs model B, who wins", separate the layers out loud first: `dsh` is a
**harness** that runs DeepSeek models, Hydrogen/Claude are **models** driven by some CLI. Model
quality comes from boards, harness capability (tools, quota, cost control, persistence) from
inspection — never blend the two into one verdict.

## Adding a new CLI engine (pi, ness, or any harness)

1. **Install in the container when the ask is "try it now"** — `npm i -g --ignore-scripts @earendil-works/pi-coding-agent` (Node ≥22.19), `pip3 install ness-agent` (Python ≥3.12).
2. **Prove the wiring without a real key**: export a deliberately invalid key and expect the provider's 401 echoing its tail. `No API key found for provider` = wrong env-var name for that provider; `Model … not found … using custom model id` = wrong model id. Keys live in host `/root/.hermes/.env`, so the container can prove the path but cannot answer a prompt — say exactly that rather than implying a working engine.
3. **Read model ids from the installed catalog instead of guessing** (`…/@earendil-works/pi-ai/dist/providers/data/<provider>.json`, take the inner `id`, e.g. `deepseek-flash`).
4. **Wrap it**: `set -a; . /root/.hermes/.env; set +a` then `exec <engine> --print …` with the model overridable by env; ship one idempotent setup script (`bin/harness_setup.sh`) under `/shared/bin/` (probe → install only what is missing → load env → one smoke line per engine, honoring `HARNESS_ENV`) and hand the user the single host command.

Full commands, flag tables and the failure-interpretation table: `references/pi-ness-engines.md`.

## Pitfalls

- **Stage work under the shared mount.** Host `/root/...` is not the sandbox's `/root`; only `/shared` (host `/root/hermes_shared`) is visible to both sides. Files written elsewhere disappear from the coordinator's view and cannot be verified.
- **Balance delta has ~$0.01 resolution.** Tiny jobs legitimately report `spend_usd: 0.0`; do not read that as free, and do not reach for the balance as a per-token meter. For fine-grained cost, read the engine's own usage records: each `dsh` run persists `~/.dsh/sessions/<path-key>/session-<uuid>/session.v4.jsonl.zstd` on the host — `zstd -dc` them all and read `data.usage` on `assistant/message` events (`inputTokens`, `outputTokens`, `cacheReadTokens`, `totalTokens`). Dedupe per (session, turn, step): usage is written twice per turn. Price with the DeepSeek table and remember peak windows (01:00–04:00 and 06:00–10:00 UTC, Mon–Fri) bill 2× off-peak — a token-derived figure quoted at off-peak rates is a floor. Full recipe: the hermes-agent skill, "usage and cost audit" reference.
- **Thinking mode is on by default for `dsh`.** Output tokens run far above the size of the file produced (a 1.5k-token module can bill ~14k output tokens). Budget output, not input.
- **A foreground `terminal` call is capped at 600s**; passing a larger timeout promotes the job to a background process. Do not re-run it — wait for it with `process_manage` (`action: wait`, itself clamped to ~180s per call) or read the log files the bridge wrote.
- **Set the cap before you launch.** `--timeout` is enforced by `timeout --kill-after=30`; a loop with no cap can run until the balance is gone.
- **`dirty_before` tells you whether the engine started from a clean tree.** If it is non-empty, you cannot attribute later changes to the engine — commit or stash first when attribution matters.
- **A green suite is not a finished job.** Without the structural/root-cause gate, a "refactor" that only renames, or a fix that special-cases the failing assertion, scores 100% green. The gate is what makes the pass mean what you claim it means.
- **Absolutise the order file before any `cd`.** A wrapper that does `cd "$WORKDIR"` and then expands
  `"$(cat "$ORDER")"` reads a *relative* path from the new directory and dies with
  `No such file or directory` / `error: a task is required` — the engine gets an empty task and exits 1.
  Resolve once at the top: `ORDER="$(cd "$(dirname "$ORDER")" && pwd)/$(basename "$ORDER")"`.
- **A `--patch` overlay replaces an entry's whole `config` block, it does not merge.** Changing
  `agent-default-model` to `deepseek-v4-pro` without repeating `provider:` starts a run that fails with
  `headless-runner (required) Missing services: agentDefaultModel` — copy the full config from
  `--dump-config`. Confirm with `--patch … --dump-config`, then one `Reply with exactly: X` smoke task
  before trusting the swap.
- **A direct `dsh headless` call needs `DEEPSEEK_API_KEY` in the launching environment.** Without it the
  engine exits with `MISSING_CREDENTIAL: llm-deepseek ... store DEEPSEEK_API_KEY`. The `hermes-coder`
  wrapper already injects it; a hand-rolled call must `set -a; . /root/.hermes/.env; set +a` first
  (the `set -a` matters — a bare `.` does not export).
- **The engine may run the tests in a different interpreter than you will.** Expect it to discover pytest through another `python3`/`PYTHONPATH` and report a pass your environment cannot reproduce — that is why the coordinator re-runs the suite itself, in its own filesystem, and reports its own numbers.

## Handing the order to the user's own harness

Sometimes the user does not want the job run — he wants the command to feed into his own `dsh` window. Then the deliverable is the prompt text and nothing else: no install, no delegation, no gate run, no "shall I execute it?". Write it, hand it over, stop.

Reach for this when the ask reads "write me a prompt/order for my harness", or the user says he will paste it himself.

What a working order contains, in this order:
1. **Role + workspace line** — who the agent is, the single directory it may touch, and what it must not modify (global `node_modules`; existing profiles only via `dsh plugin`).
2. **A "read the real API first" list** — the extension points by package name, plus the instruction to confirm each one in that package's README and **stop and report if an assumption is wrong instead of inventing an API**. Verify every name against the installed packages before writing it: a plausible-looking slot that does not exist burns the entire run.
3. **Scope** — what v1 does, what v2 adds behind a flag that is **off by default**.
4. **Non-negotiable safety rules** when the feature can destroy data: typed parameters only (never a raw command string, glob or regex from the client), two-step preview→short-lived token, an explicit allowlist, one audit line per attempt including refusals, and a unit test proving a non-allowlisted action and a path-escape attempt are both refused.
5. **Packaging and install commands** — the exact `dsh plugin --profile <p> add ...` line, loopback bind, and the SSH-tunnel instruction, because the web UI has no auth of its own.
6. **Numbered gates** the agent must run itself and paste real output for, closing with "report each one honestly — do not claim a gate passed that you did not run".
7. **Deliverable** — a README with install/run/uninstall, the allowlist guards, audit format, and a known-limits section.

Hand it over as a file when it is long. Write the body alone (no wrapper prose, no markers), keep a `.txt` next to the `.md`, attach both with `MEDIA:<path>`, and add the one-line runner so it is usable the moment it lands:

```bash
cat /root/hermes_shared/prompts/<order>.txt | dsh headless -
```

Scope destructive asks down explicitly, in the prompt and to the user: "delete data like phpMyAdmin" has no native equivalent — `dsh` has no database layer, so the honest translation is a short allowlisted action panel with guards, and saying so out loud is part of the deliverable. A prompt that green-lights an arbitrary delete is worse than no prompt.

## Reporting to this user

Reply in the language the user is writing in — this user has used both Thai and English, so match
the current thread instead of defaulting to one. Short bullets, numbers instead of adjectives: what
the engine did, measured spend, what the coordinator re-verified, and what is blocked. Do not
restate the plan or narrate the tool calls.

Finish the job before answering. This user has said plainly that reply speed does not matter and a
finished, verified result does — so do not shorten the work to answer sooner, do not ask permission
for the next obvious step in the procedure, and do not hand back a half-verified run as if it were
done. When something is blocked, say which leg failed and what you would do next, in one or two lines.

Long artifacts — orders, prompts, reports — go out as attachments (`.txt` for phone reading plus `.md`), not as a path with an instruction to `cat` it. "It is at /path" reads as a non-delivery to this user.

When a decision has two or three sane paths, give them as a **numbered list, recommended first, one line
each, then stop** — he answers with a bare digit (`2`), and a paragraph per option reads as stalling.
The same shape works for cleanup decisions (keep / remove / repurpose a service). When he pastes a whole
terminal transcript, pull the single error line out of it and answer that line; do not quote the
transcript back or re-narrate what he already sees.

A mid-run interruption ("stop stop, I want to ask you…") outranks the finish-the-job rule: drop the
build, answer the question in a few lines with the numbers, and resume only when he asks. Keep the
question about models/tools answered at the layer asked — he will re-ask more pointedly if the answer
drifts into how-to.

Second engine, free-tier quota and headless contract: `references/gemini-cli-engine.md`.
Deep dive on installing and driving the harness itself: `references/deepseek-harness.md`.
Host wrapper flag/JSON contract, verified against the live box: `references/wrapper-contract.md`.
SSH client wrapper used by this skill: `scripts/run_dsh.py`.
Sizing up models on real work (measured, not projected): `references/model-comparison.md`.
Pi and Ness CLIs — install, wiring probe without a key, model-id lookup, wrapper shape: `references/pi-ness-engines.md`.
Digest + verification marker script: `scripts/coder-digest.py`.
