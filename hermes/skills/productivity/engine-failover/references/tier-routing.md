# Tier routing — split by work weight, guard by share

Use when one team has a free tier, a cheap paid model and an expensive "pro" model, and needs a default assignment
rule instead of picking per job by feel.

## Classification (score from the job's own text)

| Signal | Weight | Tier |
|---|---|---|
| code / script / refactor / migration / deploy | 3 | heavy |
| "N hundred lines", multi-file, whole project | 3 | heavy |
| arithmetic, prices, budgets, contracts, SLA, customer quote | 2 | heavy |
| JSON / schema / SQL / API surface | 2 | heavy |
| analyse / plan / compare / decide | 1 | heavy |
| rename / format / sort | 3 | light |
| short summary / translate / classify / tag | 3 | light |
| "reply in N lines" | 1 | light |

- heavy score > light score ⇒ paid tier; otherwise free tier.
- heavy score ≥ 6 (whole-project, cross-file, big brief) ⇒ pro tier if the provider prices one.
- The weights are the decision; do not let the model-free part of the system choose its own tier.

## Share guard

- Target the share of **work**, not of calls: `FREE_SHARE` default 0.40 with a +0.05 dead band.
- Only enforce once `free + paid >= 4` for the day. With 2 samples a correct free choice pushes the ratio to 100%
  and the guard then reroutes every later light job to paid — a 1-in-6 free split that looks like a broken classifier.
- Counters live in a per-local-day file so the guard releases itself at the day boundary; nothing to reset by hand.

## Wiring into an engine runner that cannot choose models

When the runner reads a skip list before each API call:

1. Write the tier's exclusion list (`free` ⇒ skip paid; `paid`/`pro` ⇒ skip free engines) plus every engine currently
   marked dead.
2. Write the model name for call-time selection to the file the runner reads (`model.txt`), not to an env var — the
   env lives on the host and is out of reach.
3. Re-generate the skip list at the start of every run: it is a static file, so yesterday's dead engine stays excluded
   today unless the dead list is cleared when quota resets.

## Verification

- One real run per tier, then read `engine=` (and the model, if the runner prints it) out of the output — not the
  skip file you just wrote.
- Batch of ~6 mixed jobs (3 light / 3 heavy) is enough to see the split, the wall time per tier and a gate verdict per
  row; write the rows to a file so the summary is computed, not remembered.
- Compare tiers on the identical brief and record wall seconds, chars, and the same gate result. A cheaper tier that
  passes the same gate is the default; keep the expensive tier for cross-team merges and whole-project work.

## Pitfalls

- Free is not automatically slower: once a quota-dead engine is skipped *before* the call, a small job on the free
  engine finished in ~2 s against 6–9 s on the paid one. Measure per tier; the retry sleep on the dead engine (6 s +
  12 s) is usually the whole "free tier is slow" story.
- A tier decision that reroutes a job must still pass the normal gate — tiering changes cost, never the acceptance bar.
- Never let a coordinator merge add numbers that neither upstream report contained; the merge brief must forbid it and
  the gate must re-check the merged file against the source digests.
