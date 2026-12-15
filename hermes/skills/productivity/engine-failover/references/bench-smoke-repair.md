# Scoring and repairing generated code

Depth for bench runs (`bin/fight_test.py`, `bench/fight*`, `bench/weekly`, `bin/code_bench.py`) and for "fix the
missed cases".

## Score by executing

A model's score collapses for reasons that are not capability: a one-line runtime bug, a renamed symbol, a truncated
code block. All of them read as a weak engine in a results table.

```bash
python3 bin/code_smoke.py <artifact.py> --cases bin/cases/<suite>.json
```

- exit 0 = all cases passed; exit 1 = prints each failing case with the exact exception (`90m -> raise TypeError:
cannot unpack non-iterable re.Match object`).
- Cases file: `{"fn": "parse_duration", "cases": [{"arg": "90m", "want": 5400},
  {"arg": "1x", "raises": "ValueError"}]}` — an expected raise is a real case, not the absence of one. Check the
  return type too where the suite expects an `int`.
- Keep tables in `bin/cases/`: `bench/` and `growth/` are gitignored, so a case file that exists only there is not
  versioned and disappears from a fresh clone.

## Repair loop

```bash
python3 bin/fix_py.py --src tmp/<copy>.py --cases bin/cases/<suite>.json --rounds 2
```

smoke → on failure send code **plus the exception line** through the ssh bridge to `research.py` (the brief carries
`CODE_TASK:` so research.py skips its six-section report shape) → overwrite the file from the returned code block
(original kept as `<name>.bak`) → smoke again. Measured: 3/12 → 12/12 in one round, 22 s, $0 on a free engine.

- Feed the exception, not the whole suite output — a wall of case results makes the model rewrite from scratch.
- Round cap 2; if it still fails the defect is in the spec or the task statement, not the model.
- Repair a **copy**. Editing the historical bench artifact makes the previous run unfalsifiable.
- `research.py`'s own chain (and its quota skip file) means the repair costs nothing while a free engine answers, so no
  separate cost guard is needed — but read `engine=` from the run line so you know which seat actually fixed it.

## Run the whole battery without a host shell

`bin/daily_battery.sh` needs a host shell (it `cd`s into the host tree and calls `handoff.sh`, which holds the
credentials). With only the ssh bridge, reproduce the same gate rather than skipping it:

- For each suite, read its order file, send `CODE_TASK:\n<order text>` through `op=run` to `research.py`, then score
the reply with **that suite's own module** — import `bin/fight_test.py` / `fight_test2…5.py` by file path and call its
`score()` (the multi-file suite needs `score(parse_files(text))`). Never re-implement the cases: a fork drifts and the
number stops being comparable to the historical log.
- Measured with this shape: 5 suites → 67/67, ~18 s wall, $0, on the same orders and scorers the host battery uses.
- Append every run to a jsonl (`ts`, per-suite rows, totals) plus a ledger line; one number cannot show drift, and the
regression check needs the series.
- Runner: `bin/battery_remote.py` (`--only <tag>` for a single suite). State in the report that this is a bridge
reproduction, not the host script, so nobody compares it to a host run as if it were the same measurement.

## Kill ambiguous expectations before reporting a degradation

An item whose correct answer depends on an unstated convention (percentage then floor vs ceil, rounding half-up on
money, "strip then measure which side") fails on the convention, not the model — and the miss lands exactly where you
are looking for a finding. A clean-context vs noisy-context comparison first read 2/3 vs 3/3, i.e. a context-rot
result; rewording the item to hand over the count ("68 people, 13 on leave") instead of a percentage to derive gave
6/6 in both arms and no effect at all.

- Ask for a count, not a derived rate; one arithmetic path only.
- State the answer shape in the brief ("a single integer, no units") whenever a regex or number extractor grades it —
the parser otherwise scores formatting as a wrong answer.
- Re-run an unambiguous item before believing a single miss: at temperature 0 a lone miss on a clean item is a sample,
not a signal.
- Report the null result as the result. "No degradation at ~3.6k tokens on single-step questions" is a usable baseline;
what remains untested (multi-rule digests, multi-hop) is the next hypothesis, not a licence to imply rot was found.

## Report the comparison, not the verdict

Pass/fail, wall time and cost per engine side by side is the argument. Equal correctness at ~4 s/$0 against ~48 s/$0.014
and ~66 s/$0.037 is a routing decision; "the newer engine is better" is not. A suite that fell from 100% to ~95% is the
regression watchdog firing, not evidence the team improved.
