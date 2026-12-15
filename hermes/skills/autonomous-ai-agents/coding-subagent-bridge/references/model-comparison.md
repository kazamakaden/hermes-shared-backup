# Head-to-head model comparison on real work

For "which model is better / cheaper for us" questions, do not answer from vendor benchmarks or list prices alone. Run one controllable task and report what happened.

## Recipe

1. **Pick one task with an objective signal**, sized to one working session: "implement module X so the provided tests pass". Include the awkward cases (injected clock, zero/negative inputs, ordering, exact counter keys) so a plausible-but-sloppy implementation fails.
2. **Write the test suite yourself and keep it fixed.** 20-30 cases is enough to separate careful from careless. Validate the suite before measuring anything:
   - a reference implementation you wrote must go green;
   - then break one behaviour (drop a `reversed()`, off-by-one) and confirm the suite goes red.
   A suite that cannot fail measures nothing. Then add a **second, non-test gate** (a script asserting structure or absence of the buggy construct): a suite alone cannot tell a real refactor from a no-op rename, or a general fix from one that special-cases the assertion. Validate the gate the same way — starting code fails it, reference fix passes it.
3. **Give every engine the same information and the same repair budget** (e.g. up to 4 rounds with pytest output fed back). Same spec, same tests, same cap.
4. **Measure tokens from the provider's own `usage`**, not from estimates: `prompt_tokens`, `completion_tokens`, cache-hit counters. Compute cost with the current rate card and keep the rate source alongside the result.
5. **Record: solved?, rounds used, tests passed, input/output tokens, computed cost, wall seconds.** Write results to JSON next to the task so the numbers survive the session.
6. **Report the measurement and its scope**: one task at one difficulty is a data point, not a verdict. Say which class of work it does and does not license conclusions about.

## Measured so far

**deepseek-flash, raw API loop (4-round repair budget), 26-case `TTLCache` task** (TTL+LRU, injected clock, expired-vs-evicted counters, MRU ordering): 26/26 on round 1, no repair needed; 2,459 in / 14,012 out tokens; $0.0176 at peak, $0.0088 off-peak; 78 s. The suite was validated first (reference green, one `reversed()` mutation red).

**Claude side: unverified — this user has no `ANTHROPIC_API_KEY`.** Do not re-ask for one each session and do not quote Claude as if measured; the only honest statement is the arithmetic projection from identical token counts (Sonnet 5.5 $0.145, Opus 5.5 $0.290 for the run above). If a key ever appears in `/root/.hermes/.env`, run the same task through `hermes-coder --engine claude --max-budget 0.50` and replace this paragraph with the measurement.

**dsh as the engine (headless CLI, its own agent loop)**, 29-case `numfmt` task (SI vs IEC units, invalid-input matrix, format round-trip): green, tests unmodified, engineer re-ran the suite independently, 8–90 s per job. **dsh difficulty ladder — 3 gated tasks** (each with a test suite plus a structural or root-cause gate, tests snapshot-diffed afterwards): multi-file refactor (three duplicated helpers collapsed into one shared module, every caller importing it) 45 s; traceback-driven root-cause fix (mutable default argument, one failing test) 28 s; additive feature against new tests with the old suite kept green 35 s. All three: suite green, gate OK, tests byte-identical to the pre-run snapshot. Measured spend ¥0.02 across all three — below the balance endpoint's resolution, so report "under ¥0.01 per job" instead of a false per-job figure.

Scope of that result: dsh is comfortable with spec-plus-tests implementation, root-cause fixes from a failure message, and additive features inside existing code. It has **not** been measured on repo-scale reading, ambiguous design work, or tasks whose correctness nobody can encode as a command — those stay with the coordinator or go to an escalation.

One task per model is a data point, not a verdict: it licenses "comfortable with spec+tests implementation work", not "parity on cross-file refactors". A 3-task ladder widens that to "handles the three common shapes", still not "ships your codebase".

### Three-task suite (`/shared/bench2`), dsh engine, measured

Built to test the three shapes that matter, each with a machine-checkable gate *in addition to* pytest, and validated before the run (start state = the intended red/green split; a reference solution turns every gate green):

| Task | Shape | Gate | dsh result |
|---|---|---|---|
| `a_refactor` | dedupe `format_date`/`money` from 3 modules into `app/formatting.py` | 5 tests green **+** `check_structure.py` asserts exactly one `def` per helper, only in `formatting.py`, and each module imports it | 45 s, all green, first pass |
| `b_bug` | fix a real failure (`test_tags_are_not_shared_between_calls`) | 7 tests green **+** `check_root_cause.py` rejects any mutable default in the `add()` signature | 28 s, all green, first pass; fixed the default, never touched tests |
| `c_feature` | add validation + `page_info()` to existing `pagination.py` | 12 tests green (4 pre-existing + 8 new) | 35 s, all green, first pass |

Tests were diffed against pre-run copies afterwards: unchanged, so no test was weakened to reach green. Lesson: **gate structure separately from behaviour.** A pytest-only gate lets a refactor task be "solved" by doing nothing; a prose-only gate lets a symptom fix pass as a cause fix. Pair green tests with one small structural assertion and the task becomes honest.

Scope: three small-to-medium repos, all spec-and-test driven. This licenses delegating implementation, symptom-to-cause debugging, and additive features. It says nothing about large unfamiliar codebases, ambiguous requirements, or design decisions — those still need the coordinator or escalation.

## Comparing a harness to a model

"Is `dsh` or Gemini better?" is two questions wearing one coat. `dsh` is a **harness** running a
DeepSeek model; Hydrogen (and Claude, and Gemini generally) are **models** driven by some CLI. Answer in
layers and name the layer for each claim:

- **Model quality** comes from boards — coding index, terminal/agentic benchmarks — and is a
  third-party number, not your measurement. Quote the aggregator and say it moves monthly.
- **Harness capability** comes from inspection: tools, quota, timeout/accounting, session persistence,
  who re-runs the tests. No board scores this.
- **Cost** must be compared on the same unit: $/1M output tokens, and cost per representative turn
  (e.g. 1K in + 500 out), because that is what the user actually buys.

A worked comparison of the two engines this user owns (numbers from public aggregators at the time it was
written — re-check before quoting): DeepSeek V4.1 Flash scored ~56.6 on coding vs ~77.9 for Gemini 4
Hydrogen, ~19.7% vs ~54.0% on Terminal-Bench 4, at ~$0.79 vs ~$7.50 per 1M output tokens, both around a
1.05M context window, with Hydrogen carrying a free tier and DeepSeek being paid-only.

The verdict shape that follows from those layers, and the one to reuse: **the stronger model wins on code
quality, the cheaper engine wins on volume**, so route by task kind (`kind: code` → strong/free, `kind:
bulk` → cheap/paid) instead of crowning one winner. Also note where the cheap engine wins outright on
policy, not score: paid API vs free tier that trains on the data.

## Sizing "worth more" (quality per dollar)

When the ask is "who is worth more" rather than "who is better", score then divide — never eyeball it:

1. Pull the coding index and the price for both models from one aggregator each (`llmbenchmark.ai`,
   `benchleader.com`, `benchlm.ai`, Artificial Analysis). Published prices are list prices; note the date.
2. **Value = coding index ÷ $/1M output tokens.** Compare that ratio, and state both the raw scores and
   the ratio, because they point in opposite directions (the stronger model usually loses on value).
3. **Break-even in retries:** retry_ratio = price_A ÷ price_B. The dearer model is only worth buying if
   it saves at least that many repair rounds per task. A 2.7x price premium needs a 2.7x retry saving —
   a 12-16% score edge does not automatically deliver that.
4. Add the wall-clock column: time-to-first-answer often differs by an order of magnitude between a
   frontier model and an efficient one, which decides interactive use regardless of score.

Snapshot (re-verify prices and scores before quoting — they move weekly): Claude Opus 5.5 coding ~87.3 vs
Gemini 4 Hydrogen ~77.9, at $20 vs $7.50 per 1M output → Opus 2.67x dearer for ~12% more coding, i.e.
Hydrogen ~2.4x better index-per-dollar, while Opus is 21x slower to first token (348 s vs 16 s). Against
DeepSeek V4.1 Flash the same maths makes Flash ~9.5x cheaper per output token. Verdict to reuse: strongest
model wins on quality, cheapest wins on volume, and "worth more" almost always answers the cheap/free one
for a low-budget user — say which question you answered.

Caveat to state out loud: none of the aggregators publish cost-per-solved-task for these models, so
index-per-dollar is an approximation that ignores retries. Offer the only honest follow-up — run the same
order through both engines and count rounds plus tokens (the recipe above).

## Pitfalls

- **Snapshot the suite before the run and diff it after.** Copy `tests/` to `/tmp` before delegating, then `diff -rq tests /tmp/pre_tests`; an empty diff is the only cheap evidence that the engine did not weaken the tests to get green, and a `NameError` on an imported helper is the usual tell that it trimmed a case.
- **Gate the gate.** Before spending anything, confirm the starting state fails the gate (green suite + red gate is the designed start for a refactor task) and that a reference fix turns both green. A gate that passes on broken code measures nothing.

- **A too-low `max_tokens` manufactures a failure.** Output truncated mid-file yields a syntax error and a fake round-1 failure, and the wasted ceiling is billed. Set the cap well above the expected file size (16k output for a ~1.5k-token module) and treat a truncation-shaped error as a harness bug, not a model loss.
- **Thinking-mode tokens count as output.** A model that reasons to a correct answer bills many times the file size. That is real cost, but it is not "inefficiency in writing code" — report tokens, not only dollars.
- **Never present a projection as a measurement.** "Model B would have cost $X for these same token counts" is arithmetic; a real agentic run also reads files and re-reads its own edits. Label the projection.
- **Rounds-to-green changes the story.** A first-round pass is qualitatively different from a repair-loop pass; always report which one you got.
- **Different harnesses are a confounder.** A raw API loop with fed-back pytest output is not the same agent as a CLI agent that runs the tests itself. Compare like with like, or state which shape each number came from.
