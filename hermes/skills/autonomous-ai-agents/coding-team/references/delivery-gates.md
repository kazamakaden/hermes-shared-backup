# Delivery gates: numbers, style, and code smoke checks

How to add and trust a check that runs before work leaves the stack. Three layers exist:
numbers/language (`bin/check_output.py`), Thai style (`bin/check_style_th.py`), and executable
code (`bin/code_smoke.py` / `bin/fix_py.py`). A wrapper (`bin/gate.sh`) runs the first two together.

## Never edit a manifest-pinned checker — wrap it

`check_output.py` and the other gate scripts are pinned by sha256 in the host executor manifest, so a
one-line edit makes every bridge `op=run` answer `hash mismatch (tampered)` until the owner re-pins.
When a gate needs a new rule, add a NEW script and make a wrapper call both, in that order. The pinned
file keeps its hash; the pipeline gains the rule. Print a single combined `GATE: PASS/FAIL` line from
the wrapper so callers do not have to know which layer failed.

## `check_output.py --nums` parsing

Pass **one value per flag** (`--nums 16 --nums 2026 --nums 98.8`). A comma-joined list collapses: the
allow-list parser groups thousands (`\d+(?:,\d{3})*`), so `2026,2025,2024` becomes one token
`20262025…` and nothing matches. Symptoms look like the gate rejecting numbers you clearly supplied —
re-run with repeated flags before touching the text.

Also expected, not bugs:

- Digits inside URLs and arXiv-style ids are scanned (`2308.10144`, `202610.0937`) — permit them
explicitly or the gate fails on a citation.
- `ที่สุด` is flagged as a comparative claim anywhere in prose.
Rewrite headings and claims as questions (`ทำไม X จึง…`) or attach the number to the sentence.

## Designing a lexical style checker (Thai or any language)

1. Skip the lines that are *about* the rule, not written under it: table rows (`|…`), fenced code,
   spans in quotes (`“…”`, `"…"`, backticks), lines stating a prohibition (`ห้ามใช้คำ…`, `- ห้าม…`),
   and titles phrased as questions (`…ทำไม…`, trailing `?`). Without this the checker fires on its own
   documentation and looks useless.
2. Gate filler adverbs (`อย่างมาก`, `อย่างยิ่ง`) on the **absence of a digit in the same line** — in a
   research report they usually sit in a sentence that already cites a number.
3. Measure on the real corpus before adopting. Run it over recent deliverables and count files hit and
   total hits; tune until false positives reach zero while synthetic violations are still all caught.
   A rule that fires on half the library is noise, not quality control.
4. Keep the list short and mechanical. A word list cannot judge whether a number supports the claim —
   say so, and leave that to the reader; do not pretend the checker covers it.

## Adoption must be data-driven, including removal

Log every invocation to a `.jsonl` (`ts`, exit code, hit count, source file) inside the wrapper. Ship a
verdict script that counts runs and hits over a window and prints a decision (`remove` after N runs with
zero hits, `keep` otherwise), then schedule one job to run it and act. That is how tooling earns its
keep without a standing argument: if a checker never fires on real work, it gets deleted automatically.

## Code smoke + one repair round

Score generated code by **running** it against a canonical case table before recording the result:
import the file, call the target function per case, compare value or expected exception.
`bin/code_smoke.py` does this; `bin/fix_py.py` adds the loop — smoke, feed the exact error back to a
free engine, re-smoke, max two rounds, keep a `.bak`.

- Reuse the suite's own `score()` / `extract_code()` / `parse_files()` via `importlib` instead of
  writing a second scorer; a hand-written scorer silently diverges from history.
- Recognise the class of bug this catches: plausible-looking code that raises on every input (an
  iterator unpacked as a tuple scored 3/12 while the source read correctly). "Looks right" is not
  evidence — the smoke run is.
- Report repair rounds with numbers: `3/12 → 12/12 in 1 round, 22 s, $0` beats "fixed".
