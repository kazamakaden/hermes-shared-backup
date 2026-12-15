# Engine / prompt differential testing (host, $0)

How to answer "does X make the models understand better?" with a number instead of an opinion, on Kamin's
VPS stack. Everything here runs on the host (`ssh root@172.17.0.1`, keys in `/root/.hermes/.env`) and costs
$0 when Groq / OpenRouter carry the load.

## 1. Pick the comparison, then hold everything else fixed

Same task text, same allowed facts, same `temperature`, same `max_tokens`, same answer contract — only the
factor under test changes. Two factors can be crossed cheaply:

| Design | Cells | Answer |
|---|---|---|
| role × header | nothing / role / header / role+header | which lever drives format compliance |
| engine sweep | one cell per seat | which seat answers at all, and how fast |
| n repeats | 2 per cell minimum | separates a real effect from one lucky sample |

`bin/order_vs_noorder.py` (level 1) and `bin/order_vs_noorder2.py` (level 2) are the role × header pair;
`bin/persona_ab_test.py` / `persona_ab_test2.py` compare "three voices in one call" against sequential passes;
`bin/role_vs_norole.py` isolates the persona line. Copy whichever is closest instead of writing a new harness.

## 2. The task ladder — climb until the task discriminates

| Level | Task | What it measures | Outcome to expect |
|---|---|---|---|
| 1 | single function, obvious bug (`round()`, zero length) | format compliance only | every engine passes → **no capability signal** |
| 2 | subtle single-file bug (mutable default, half-to-even rounding) | attention to edge cases | still often 100% |
| 3 | 3-file package + failing-test transcript, cause hidden across files | multi-file reasoning | first level that separated seats (once, weakly) |
| 4 | write a function to a 7-rule spec, graded by hidden tests you run on its code | construction, not reading | all seats 11/11 — separates speed only (groq 1.7 s vs dsh-pro 48 s) |
| 5 | spec whose rules conflict, with an explicit "this rule wins" exception | reading precedence | 100% everywhere |
| 6 | fix a broken helper while keeping the public signature | surgical edits | 100% everywhere |
| 7 | one paragraph obeying ~12 simultaneous rules (length, banned chars, bullets, ending) | constrained generation | separates only when the rule set is valid — see §3 |
| 8 | money formatting that must use `Decimal` + `ROUND_HALF_UP` | numeric precision traps | 100% everywhere once expected values are computed in the grader |
| 9 | messy text → strict JSON schema | extraction fidelity | 100% everywhere |
| 10 | spec that is logically impossible; answer must name the contradiction and propose a fix | reasoning about impossibility | **the only clean separator left** — groq missed the "why" in 1 of 3 runs, both DeepSeek seats got 3/3 |

A task where every candidate scores 100% ranks nothing — say that in the report instead of declaring a winner.
When levels 1–9 all saturate, the honest verdict is "every seat is reliable at this scale; the differences that
remain are wall time (6–28×) and reply length", and level 10 is where you look for a real gap.
Add a stress case (2,000-char input, tight budget) when the task is algorithm-shaped.

### 2b. Levels 11–40 — generate the ladder instead of hand-writing tasks

Hand-writing 30 more tasks is how a session dies. `bin/levels11_40.py` synthesises them: `--levels 11-40`
`--engine GROQ,WORKER/dsh,ADVISOR/dsh-pro` `--workers 8`. Seven families rotate (`CYCLE = "BBCDEFHDGFE"`):

| Family | Task shape | Difficulty knob |
|---|---|---|
| B | implement `range_span(lo, hi, step)` to a spec | number of hidden cases 3→10 |
| C | one paragraph obeying N rules | 4→10 simultaneous rules |
| D | `fmt(str)` money with `Decimal` `ROUND_HALF_UP` | decimal places 2→4 |
| E | messy invoice text → strict JSON | field/messiness count |
| F | impossible/contradictory spec, must name the conflict | 5 rotating contradictions |
| G | needle in a haystack of filler paragraphs | 4k→24k chars of distractors |
| H | multi-step arithmetic, exact integer answer | 2→5 operations |

- **Rotate families on purpose.** A leader who wins only on arithmetic is a specialist, not a leader; the rotating
  cycle forces every candidate to face all seven shapes before any verdict.
- **Every expected value is computed in the generator** (`sum(range(...))`, `Decimal.quantize`, the sequential
  arithmetic), never typed by hand — a hand-typed expected value is a typo that reads as a model failure.
- **Wrap the per-task body.** `ex.map()` re-raises the first task exception in the consumer, so one bad grader
  kills a 90-call sweep before anything is written to disk. `try/except` inside the job → error row; and run the
  sweep with `nohup … > /tmp/sweep.log 2>&1` so a dead process is visible instead of silently missing.

### 2c. The multi-turn stateful family ("agentic long")

Single-shot tasks saturate long before they stress conversation state. A six-turn chain where every question uses the
previous answer measures a different failure mode — dropping or corrupting a value computed three turns ago.
`bin/agentic_long.py [engine …]` runs it: T1 total → T2 −10% → T3 count items over 100 → T4 add an item → T5
difference → T6 return all five values as one JSON object, each graded exactly.

- **Feed the history back, including your own replies.** Keep an accumulating `messages` list (`user` question,
  `assistant` reply, next `user` question) — a fresh call per turn measures nothing but arithmetic.
- **Only direct-API seats can run this family.** `handoff.sh` seats (`dsh`, `dsh-pro`, `cf`) are single-shot
  wrappers with no message history, so exclude them from the row and say why; scoring them 0 would read as a
  capability verdict.
- **Do not put an error string back into the conversation.** One `429` reply appended as an assistant turn poisons
  every following turn, and the seat scores 0/6 for a rate limit. Check the reply *before* appending: an `ERR …`,
  `429`, timeout or empty body ends that engine's thread as `blocked` at turn N.
- Measured here: groq 6/6, zai (glm-4.5) 6/6, cer 5/6 — cer's miss was `Requests per minute limit exceeded` on the
  last turn, i.e. a blocked row. The headline is "free seats hold state across six dependent turns", not a ranking.
- **Say what the family cannot tell you.** It compares our seats with each other; it is not a stand-in for
  hour-long frontier agentic work. When Kamin asks "our team vs <frontier model>", give three separate blocks —
  our measured rows, the frontier numbers **with the aggregator named** (`LLMBenchmark Index`, `SWE-bench Verified`,
  `LMArena`), and one explicit line that the tasks differ so the columns are not comparable. Never blend the two
  into a single score, and never let the reply imply our stack beat a model we could not run.

## 3. Grading contract (deterministic, no judge)

- **Demand a schema.** For level 3 require a single JSON object, e.g. `{file, symbol, cause, fix}`, and grade the
  parsed fields: `file` must name the real module, `cause` must contain a cause keyword. Prose grading through
  keyword grep over the whole reply is how a correct answer gets marked wrong and a 429 payload gets marked right.
- **Parse every bracket group that loads, and prefer the LAST one for JSON-answer tasks.** Fenced *code* drafts go
  longest-first (an engine redrafts and the final block is the longest), but a reply with a reasoning preamble
  usually echoes scratch JSON before the answer, so the final object is the *last* parseable one. Check the chosen
  object's keys against the requested schema before believing it, and log the raw reply of any row the contract
  fails — a schema mismatch is a format finding, an unparseable reply is a blocked row.
- **Classify rows before scoring** — `ok` / `blocked` (429, quota, curl timeout, empty content, `ERR …`) / `wrong`.
  Averages exclude `blocked`; the log names which seats were blocked and why. A blocked row is a stack finding,
  never a model verdict.
- **Strip the wrapper, and cut the handoff tail first.** `dsh` prints a model listing plus a `dsh: reasoning:`
  block; slice from the reasoning marker and drop ANSI codes before checking both the answer and the line/format
  contract. `handoff.sh` also appends `--- exit=0 log=/root/hermes_shared/logs/<slug>.<engine>.<stamp>.log`, and
  that filename is full of digits: a "last number in the text" grader read the stamp (`…142310.log`) instead of the
  answer and scored two seats 0/1 on an arithmetic task they had answered correctly (36140). Truncate at the first
  `--- exit=` and drop `[llm-…]` lines before any numeric or JSON grading, then re-score the affected families —
  a grader artefact that hits some seats and not others turns into a fake capability gap.
- **Prove the test is passable before you grade anyone with it.** Write a passing answer by hand and run it
  through the grader; if it scores below full marks, the rules contradict each other and the models are being
  blamed for an impossible test. A 12-rule paragraph spec banned all digits while also demanding bullets
  `1) 2) 3)` — a hand-written answer scored 9/12. Fix the rule ("digits allowed only as list markers"), re-check
  the hand answer at 12/12, then re-run the sweep.
- **An empty or near-empty reply scores 0, not partial credit.** Rules phrased negatively ("contains no digits",
  "no English") are satisfied vacuously by an empty string, so a truncated reply grades higher than a real attempt.
  Require a minimum body length before applying the rule list.

## 4. Harness hygiene that has already cost a rerun

- One request-body file **per call** (`/tmp/ob_<hash>.json`), never a shared `/tmp/body.json` across threads —
  a sibling overwrites the model id and the provider answers `model_not_found`.
- Read `.env` last-match-wins, like the shell: an env helper that returns the first `KEY=` line sends another
  provider's model id.
- `max_tokens` ≥ 2000–2500 for reasoning models; 600 is consumed by thinking and `content` comes back `null`.
  A null/None must become `""` in code or one row aborts the whole sweep.
- `ThreadPoolExecutor(max_workers≈5–8)` over (engine × condition × repeat) keeps a 40-call sweep near 2 minutes;
  run it with `timeout 550` so it stays in the foreground instead of being promoted to a background job.
- Every concurrent engine call needs its own order/prompt file when it goes through `handoff.sh`.
- **A lost background wrapper is not a dead sweep.** When the tool reports a backgrounded `ssh` job as "lost" or
  the exit code arrives as 255/‑1, the remote `python3 bin/<sweep>.py` is often still running under `nohup` — and a
  second launch then doubles the calls, splits the sample and quietly distorts any comparison. Before rerunning,
  `ps -eo pid,etime,cmd | grep "python3 bin/<sweep>" | grep -v grep` and look for an existing
  `logs/<sweep>_<stamp>.json`; kill the stale PID by number, keep one run, and only then relaunch with a new `--tag`.
- **Do not `str.format()` a prompt template that contains literal braces.** Spec text like `{m}m` or
  `{"file": str}` is read as a format field and the generator dies with `KeyError: 'm'` before a single call is
  made. Build the prompt with `.replace("{seat}", seat)` (and keep the braces doubled only if you really do use
  `format`), or the failure looks like a task bug instead of a template bug.
- **Persist as you go.** A sweep that only writes its JSON after the executor drains loses everything if the matrix
  dies; append each row to a JSONL and rebuild the summary from the file.

## 5. Quota policy during sweeps

- Gemini free tier is ~20 `generateContent`/day. One 40-call sweep will exhaust it — plan the sweep on
  Groq/OpenRouter and keep Gemini for the leg that needs quality, or expect `429 … limit: 20` rows and label them.
- `bin/quota_guard.py add <engine>` is called by `handoff.sh`; `check` exits 3 when the day's budget is gone and
  `route.sh` demotes Gemini accordingly. `kind: short` orders start at Groq for exactly this reason.
- `openrouter/free` is a router: same prompt, different serving model per call. Its empty reply is a router fact,
  not a refusal — report it as "no answer".
- **Why the router returns empty:** `max_tokens` covers reasoning *and* the answer, so a reasoning model spends the
  whole budget thinking and `content` comes back `""` while `finish_reason=length`. Pinning a concrete
  non-reasoning model (`cohere/north-mini-code:free`), sending `"reasoning": {"exclude": true}`, and walking a
  fallback list fixes short prompts; it does not fix long ones — several free models are also rate-limited upstream
  (`429 … temporarily rate-limited upstream`). Cap the prompt length (`OPENROUTER_MAX_CHARS`, default 1500) and
  exit non-zero above it so the chain moves on instead of burning ~90 s per attempt. A 3-file prompt through the
  pinned model + fallbacks still returned nothing after 86 s: treat OpenRouter as a short-prompt seat only.

## 5b. Engine fit by task family (measured)

A seat's overall score hides what it is *for*. Run each new provider through one case per family before it joins the
chain — "it answered OK" only proves the key works.

| Family | groq `gpt-oss-120b` | dsh-pro | dsh | cf `llama-3.3-70b` | gemini | openrouter |
|---|---|---|---|---|---|---|
| impl-spec code | 100% (2 s) | 100% (48 s) | 100% (11 s) | **100%** | 100% | short prompts only |
| strict JSON extract | **100%** | 100% | 96% | **0%** | 100% | — |
| many simultaneous rules | **30–40%** | 94% | 96% | 50% | 100% | — |
| impossible/contradictory spec | 80% | 100% | 93% | not measured | — | — |
| long context with distractors | 100% | 100% | 100% | — | — | blocked by length gate |

- **Groq is the JSON + speed seat and the weakest rule-follower.** Use it for extraction and short code, and route
  anything with more than ~4 simultaneous format rules to a DeepSeek seat.
- **A 70B instruct model is not a schema engine.** Cloudflare's Llama 3.3 answered code 3/3 and strict JSON 0/5; the
  failure is the contract, not the language ability.
- **Verbosity and fabrication move together.** The seat that wrote 10k-char replies also invented figures in 7 of 8
  depth scenarios — see the depth section in SKILL.md before giving such a seat any numeric claim.
- **The two newest free seats land in the same band with opposite holes.** Cerebras `cer` = code 3/3, JSON 5/5,
  rules **1/6**; Z.ai `zai` (on the `glm-4.5` fallback) = code **0/3**, JSON 5/5, rules 4/6. Neither is a groq
  replacement; each covers one family the other misses, which is what makes a mesh worth wiring.
- **Record the model id that actually answered.** A provider that internally falls back (Z.ai `glm-4.7-flash` →
  `glm-4.5-flash` on `1305 service overloaded`) otherwise turns a flagship's score into a small model's score; the
  `*_engine.py` wrappers print `model=<id>` on stderr for exactly this reason — put it in the row.

## 6. Reporting

One line per seat: answered? / correct? / seconds / chars. Then: accuracy **among rows that answered**, the n,
and the single number that would change the verdict. Never headline a saturating task as a win, never quote a
persona prompt as an accuracy lever, and state plainly which cells were dropped as blocked.

## 7. Declaring a leader — the rule, fixed before the data arrives

Kamin asks "who is the leader agent?" and expects a name plus evidence. Fix the criteria **in advance** and apply
them mechanically, so the pick cannot be rationalised after seeing the table. `bin/leader_board.py` implements all
four:

1. **Paired comparison, not raw averages.** Compare seats level by level (same task, same grader) and score the
difference; unpaired averages hide that every seat is fighting the same task.
2. **Exact two-sided sign test on the paired differences** (`math.comb`, no scipy): count wins/losses, take
   `p = 2·Σ C(n,i)/2ⁿ` for `i ≤ min(wins, losses)`. Prefer this over bootstrap CIs at small n — an evaluation-methods
   source (llm-guidelines / eval guidance) warns bootstrap intervals are biased below ~100 samples and recommends
   rank/non-parametric tests; record which test you used.
3. **Require a practical margin, not just p<0.05.** With saturated suites (95–99%) a 1–2 point gap is noise; a
   difference below ~5 points is not a leader, it is a tie with rounding.
4. **Require wins across ≥3 different task families.** A seat that only wins the arithmetic family is a specialist.

If the three gates do not all pass, the answer is **"ยังไม่มีผู้นำ"** plus the one change that would settle it
(more levels, a harder family, or repeated runs at the deciding level). Say that plainly — inventing a winner
from a 3-point gap is the failure mode Kamin is paying attention to.

- **Report the loser's cost too.** Groq at 1.7–2 s and dsh-pro at 48 s score the same 11/11 on level 4; a leader
declared on accuracy alone hides a 28× cost difference. Quote mean wall time and mean reply chars per seat beside
  every score.
- **Never announce a leader from a run that died.** If the sweep crashed or half the rows are `blocked`, the table
  is a sample of the surviving cells, not a ranking. Rerun first, then name.
