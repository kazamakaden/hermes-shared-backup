# ORDER standard, shared state, and engine scope guards

Conventions that keep a multi-seat stack coherent when seats are API calls, not agents. Each rule below exists
because the naive version silently did the wrong thing. (SKILL.md is at its size cap, so this file is reached via
the skill's `linked_files` list.)

## 1. Every ORDER carries a contract, not just a job line

One file, two blocks, validated by `bin/check_order_std.py`:

```
ORDER:  <slug>
TO:     <seat>
JOB:    <result>            <=50 chars, all six fields
DONE:   <measurable check>
FORMAT: <answer shape>
REPORT: ทำ/ได้/ติด/ต่อ 4 บรรทัด

## PROGRAM
STEPS:    <ordered steps>
FILES:    <files allowed to touch, plus what is off-limits>
DONE:     <evidence that must be attached: exit=0, tests n/n, gate PASS>
ROLLBACK: <how to undo — usually `git checkout -- <file>`>
```

- The validator must **call the existing header checker** (`check_header.py`) instead of re-implementing the
  50-char rule; two copies drift and the weaker one wins.
- Wire it into the router as **warn-by-default** (`[route] WARN: ORDER …`) with `STRICT_ORDER=1` to block
  (non-zero exit). Blocking by default freezes every legacy order the day the rule ships.
- Expect retro-compliance to be terrible — a fresh validator over a month of orders passed 2 of 86. Report that
  number instead of retro-fitting old files; the rule applies to orders written from now on.
- Header fields are not free text: a 53-character `JOB:` fails the gate, so write the job as a noun phrase
  (`SQLite: ยอดรวม region/เดือน + RANK`) rather than a sentence.

## 2. Shared context between two seats is a file the harness injects

Seats are stateless API calls; they cannot read a file or chat with each other. "Shared context" only works as:
harness reads a capped excerpt → prepends it to the brief → appends one record after the run.

- Store append-only (`state.jsonl`, one JSON line per job: slug, searcher, writer, cites, nums, status) and
  regenerate a human-readable `STATE.md` from the tail. Cap the injected excerpt hard (~1,200 chars) — the
  measured cost of the injection was ~84 tokens/job, while injecting the whole log grows input on every call and
  is exactly the expense the log was supposed to remove.
- **Inject on every branch that writes the brief.** A retry/repair branch that rewrites the brief drops the context
  block and the second attempt runs blind — check the *final* brief file, not the first write.
- Say in the brief what the excerpt is *not*: borrowed context for continuity, never a source of figures. The
  fact-check gate builds its whitelist from the digest, so a number copied out of the state file fails the run.
- What it buys: the orchestrator stops re-pasting history into each handoff (its turns are the expensive token),
  and duplicate searches become visible. What it does not buy: autonomy — with no harness call, nothing reads it.

## 3. Engine scope is enforced at two places, and the chain is the one that matters

An engine reserved for one kind of work (paid coding seat, frontend specialist) must be filtered **out of the
fallback chain** for every other kind. Remapping the primary engine only moves it one slot down, where it still
runs as the fallback and bills for work it was never meant to take.

```bash
# primary remap by kind
case "$KIND" in sql|rust|typescript|bigcode|refactor) ENGINE=samba ;; esac
# then: strip it from chains where it must never appear
case "$KIND" in thai|copy|research|report|writing)
  CHAIN="$(echo "$CHAIN" | tr ' ' '\n' | grep -vx samba | tr '\n' ' ')" ;;
esac
```

- Prove both paths with dry runs: the allowed kind, and a forced `engine: <specialist>` order on a forbidden kind
  (the second must print the remap reason and a chain without the seat).
- A specialist with its own escalation target (frontend: primary model → stronger paid model, **not** the free
  batch engine) needs a flag set in the kind map plus a dedicated chain pair; otherwise the generic dead-list
  remap quietly routes it to the cheap engine the owner excluded.
- Dead-list remap belongs before chain construction; print the chain after every filter, or the dry run reports a
  chain that will never execute.

## 4. Documented is not implemented — audit the counter, not the docstring

Before believing any guard, run one real job through it and look for the number moving:

- a dollar cap that no caller feeds stays at `$0.00` forever while request counts climb — check the quota file
  after a real run and give the engine's own wrapper the job of passing measured cost;
- a validator that exists but is not called by the dispatcher protects nothing — grep the dispatch path for it;
- a seat described as "Docker sandbox" cannot be verified from inside a container without the socket, so record
  it as untested rather than assumed.
