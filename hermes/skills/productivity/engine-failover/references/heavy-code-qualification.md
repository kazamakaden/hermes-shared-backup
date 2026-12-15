# Qualifying a coding seat by executing its output

A seat becomes "HEAD CODING" only after its code has been **run**, in every language it will be trusted
with, against expectations computed in code. Reading the output, or checking that it looks idiomatic, scores
a broken answer and a correct one the same.

## The battery (three runtimes, three failure classes)

1. **SQL — logic and window functions.** Seed a throwaway database, ask for one query only, then run the
   returned SQL against the seeded data and compare rows:

   ```bash
   python3 - <<'PY'
   import sqlite3, pathlib, re
   db = sqlite3.connect('/tmp/q/t.db')          # seeded earlier with the same schema
   q = re.search(r"```sql(.*?)```", pathlib.Path('out.txt').read_text(), re.S).group(1)
   got = list(db.execute(q))
   print('match:', got == EXPECTED)             # EXPECTED built in code, never in the brief
   PY
   ```

   A window function (`RANK() OVER (PARTITION BY …)`) is the cheapest way to separate a seat that knows SQL
   from one that emits `GROUP BY` shapes that happen to run.

2. **TypeScript — types that must survive a run.** Ask for one file: a discriminated union (`Result<T>`),
   one generic function, and a `main()` that prints a single JSON line. Node ≥22 strips types natively, so
   `node main.ts` is the whole toolchain — no `tsc` install, no `npm`. Forbid `enum` and any import so the
   file stays self-running, and require `main()` to actually be called: a file that only *defines* the types
   prints nothing and reads as an empty answer.

3. **Rust — compile plus iterate.** Ask for one file, no external crates, with a `main()` that prints one
   JSON line (e.g. LIS length + a grouped/top-n result). Then:

   ```bash
   rustc -O -o /root/probe_rs /tmp/q/main.rs && /root/probe_rs   # binary OUTSIDE /tmp: tmpfs is noexec
   ```

   A `Permission denied` on the run step is the filesystem, not the build — it reads exactly like a broken
   program if you do not move the binary to an exec-allowed path first.

## Scoring pitfalls

- **Compute the expected answer in code, never hand-write it into the brief.** A brief that states its own
  expected JSON can be wrong: a `top-n` expectation listed one item for a key that had two eligible items
  at `n=2`, so a correct implementation scored as a mismatch. When output disagrees with the brief, re-derive
  the expectation from the spec before scoring the seat — the brief is a test, not the oracle.
- **Extract only the fenced block before running.** "Reply with only code" still yields bullets and a
  summary after the fence often enough that the runner must strip to the fence; keep the prose as a separate
  note (it is a rule-following signal, not a code failure).
- **Record wall time and in/out tokens per case.** They are what set the price per job and therefore the cap
  (see below); latency quoted by the vendor is not a measurement.

## Cap sizing that follows the job weight

Set the pay-per-token seat's USD cap from the **heaviest** job class it will carry, times the jobs per day
you actually expect — not from the lightest. Caps tuned on small jobs ($0.001) become a wall the moment real
work arrives: at a $0.02/day cap, big-code jobs at ~$0.008 each stop the seat after two or three calls, and
the seat reads as "unreliable" when the guard is what refused. A heavy coding job on a 120B model runs
0.001–0.008 USD, so a 0.10 USD/day cap covers ~12 heavy jobs while capping the month near 3 USD; state that
worst-case monthly number when you change a cap.

## What to report back

A table of case × result × how it was verified (exact command), the measured step limit for agent use, and
any failure mode that is silent (a wrong number with `finish_reason: stop` is the dangerous one). "Compiles"
and "looks right" are not rows in that table.
