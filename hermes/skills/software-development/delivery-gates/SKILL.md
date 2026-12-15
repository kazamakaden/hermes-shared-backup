---
name: delivery-gates
description: "Ship checkers that catch real defects before hand-off."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [quality, gates, lint, checkers, delivery, verification]
    category: software-development
    related_skills: [coding-team, webapp-testing, host-hermes-bridge]
---

# Delivery Gates

A gate is a script that runs before work is handed over and can fail it: numbers must be traceable,
style rules must hold, a page must have its a11y block. Gates exist because a checker that runs beats a
review that might.

## When to Use

- The team (or you) keeps shipping the same class of defect twice: invented numbers, filler words, a page
  with no reduced-motion block, a footer swallowed by a utility class.
- A written guide already states the rule and nothing enforces it — convert the guide into a checker.
- A checker exists and needs a decision: keep it, loosen it, or delete it.

## Procedure

1. **Pick only mechanically decidable rules.** "Every number has a source", "each interactive element has
   `:focus-visible`", "no `transition: none` inside a reduced-motion block" are checkable. "Looks luxurious" is not.
2. **Add a new script; do not edit one that is already pinned.** A checker invoked through a
   hash-checked manifest (host-exec bridge, CI, packaging) rejects edits with `hash mismatch` and blocks
   every caller until the owner re-pins — add the new file and a wrapper that runs old + new.
3. **Separate prose gates from code gates.** Number/word rules applied to source files produce noise; route
   by extension in the wrapper (`*.py *.ts *.tsx *.js *.sh *.html *.css` skip the prose gate; `*.html` gets
   the front-end gate).
4. **Validate against the real corpus before trusting it** (see `references/checker-validation.md`).
5. **Log every run** (timestamp, pass/fail, hit count, source) so the keep-or-remove decision is data.
6. **Give the gate a decision rule and an executor.** "Zero hits across N runs in the window → delete" plus a
   one-shot job that performs the deletion and commit; otherwise dead ceremony accumulates.

## Pitfalls

- **A checker's false positives are worse than its misses.** Firing on its own guide (quoted examples, table
  rows, `- ห้าม...` rule lines, titles phrased as questions) teaches everyone to ignore the output. Skip those
  text classes explicitly and re-measure.
- **Allow-list flags often parse worse than the text they guard.** Verify the flag's own parsing with one
  passing case before blaming the content — a comma-joined allow-list can be re-tokenised as
  thousands-grouped numbers, so every real value still fails. Separate the values with **spaces**, not
  commas: `--nums "2007 4 66807 0.83"` passes where `--nums "2007,4,66807"` loses `4,66807` as one bogus
  token (any `N,NNN` pair is read as a thousands group). When a token you know you passed still fails,
  assume the allow-list parsing before touching the prose.
- **Concrete recipe for Kamin's `check_output.py` / `check_header.py`** (exact invocations, what the regexes
  reject, how to build the number list, why URL digits count): `references/team-gates.md`.
- **Citation identifiers count as numbers.** An arXiv-style id must be allowed verbatim as one token, not as
  its parts.
- **Superlatives are usually rejected with no numeric escape.** Rewrite the claim as a measurement instead
  of widening the allow-list.
- **A checker that treats a transport error as a pass hides total failure.** A probe whose pass condition is
  "the result string contains a `/`" reported `ผ่านทุกข้อ` while all three rows were `ERR HTTP 403`; every
  verdict must require an explicit success token per row (`4/4`, `PASS`), never the absence of a marker.
- **A standard enforced only at dispatch time does not retro-fix what already exists — count compliance before you
  quote the gate.** A new ORDER format (6-field header + a `## PROGRAM` block with STEPS/FILES/DONE/ROLLBACK) passed 2 of
  86 existing files the first time it was swept, because the validator only ran on the way *out* while the archive was
  written under the old convention. Two consequences worth planning for: never answer "we now comply" from the gate
  being green on one file — run it across the corpus and report `pass/fail`; and make the dispatch-time check
  warn-then-block (`WARN` by default, hard fail under `STRICT=1`) so adopting a new standard does not instantly break
  every caller or every historical order. Pair the sweep with a template file in the orders directory so new work has
  one shape to copy.
- **A passing gate is not a quality claim.** It proves the enumerated rules; say which rules ran and which
  judgement stayed human. For pages, pair the static gate with browser-measured values —
  `references/frontend-rules.md` has the rule list and the measurement recipe.

## Reporting the result

State the gate name, the pass/fail counts, and the one or two defects it actually caught, with the command
that reproduces it. When the gate found nothing on existing work, say that too — "0 hits across N files"
is what justifies deleting it later.

## Working style around gates

- Reversible changes (loosen a rule, revert a patch, delete a checker that never fires) are decided and
  done, not proposed: make the change, keep it recoverable via git, report what changed and how it was
  verified. Asking again after "no need to ask me" reads as not listening.
- Close any work message with the four lines ทำอะไร / ได้อะไร / ติดอะไร / ต่ออะไร, numbers attached.
- Cost first: run gates and checks on free engines, say which engine produced which result, and treat paid
  models as off during peak-pricing hours unless the work cannot be done otherwise.
- When a teammate's report contains a command, count, or citation, verify it against the source before
  repeating it — invented install commands and invented numbers are the normal failure mode of a free writer.
