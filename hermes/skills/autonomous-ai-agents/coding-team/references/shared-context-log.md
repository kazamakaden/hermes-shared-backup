# Shared context log between seats (a "group chat" for stateless engines)

Seats are API calls with no memory of each other. A chat room between them is therefore an illusion: the only
thing that works is a **capped state file that the harness injects at call time and writes back after the job**.
Build it as state, not as conversation.

## Shape

- `research/state.jsonl` — append-only, one JSON line per job: `ts, slug, searcher, writer, cites, nums, verdict, trim`.
  This is the audit trail; it also survives a lost chat transcript.
- `research/STATE.md` — regenerated from the last ~20 jsonl rows, one readable line per job. Human-facing.
- `bin/shared_state.py read --cap N` prints the tail (newest rows only) for injection; `add` appends and regenerates;
  `tail --n K` for inspection. Keep the read cap in **characters**, ~1,200, never "the whole log".
- The caller (e.g. `bin/deep_team.py`) reads the excerpt before writing the writer brief and appends one line after the
  critic returns.

## Rules that decide whether it pays

- **Inject at every brief-writing site, including the strict-rewrite path.** Route all brief writes through one helper
  (`write_brief(path, text)` that writes text then appends the state block). When the retry branch wrote the brief
  directly, the injection was silently dropped — both runs produced identical brief sizes and the log looked installed.
- **Frame the state as context, not as evidence.** Say in the injected block that figures must still come from this
  job's digest. Otherwise the writer quotes an older job's numbers, which are not in the digest whitelist, and the
  critic rejects a report that was built from its own history.
- **Price the injection, not just the feature.** Measured: +294 chars ≈ 84 tokens ≈ $0.00003 per writer call at 1200-char
  cap. State the delta when proposing the feature — the owner's objection is always "does this cost tokens".
- **The saving is planner turns, not engine calls.** Engines cannot read files by themselves, so nothing is saved unless
  the alternative was the planner re-pasting context into a new message. Say that plainly; at a few research jobs per
  day the gain is cents.
- **Keep the verdict in the log even when it fails.** A line recording `verdict=FAIL` plus which gate failed is the most
  useful record for the next run; dropping failures makes the log look like a success ledger.

## Verifying it, cheaply

1. Run the pipeline once with no log: capture the brief size.
2. Run again: the brief must grow by roughly the state block (`+~300 chars`), and `STATE.md` must contain both jobs.
3. If the size is unchanged, the injection point is wrong or a rewrite branch overwrote it — that is the bug, not the
   feature.

## When not to bother

- Fewer than a handful of multi-step jobs per day, or a pipeline with a single writer call per job.
- Any design that injects the full log on every call: input cost grows per job and eats the whole saving.
