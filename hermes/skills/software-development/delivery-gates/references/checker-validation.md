# Validating a new checker

Target: **true positives at 100% of injected defects, false positives ≈ 0 on the real corpus.** Either
number alone is misleading — a checker with no FPs and no TPs is decoration.

## 1. Run it on the corpus that already exists

Point it at the delivered work (reports, guides, docs, generated pages), not at a toy fixture. Record
`files scanned`, `files flagged`, `total hits`.

## 2. Attribute every hit, then encode the skip class

Recurring false-positive classes:

| Class | Example | Rule |
|---|---|---|
| Table rows | a comparison table of banned/required words | skip lines starting `|` |
| Quoted examples | a wrong→right pair in a style guide | skip lines with ❌/✅, strip text inside quotes/backticks before scanning |
| Prohibition lines | a bullet that states the ban itself | skip lines that state the rule |
| Question titles | "why is X better than Y" | skip lines containing the question marker or ending `?` |

After each skip rule, re-run and re-count. Stop when the remaining hits are genuine; if a hit is only
"borderline", prefer keeping the rule out of the checker over adding another exception.

## 3. Prove detection on synthetic defects

Copy the good artefact and inject each defect one at a time — remove the a11y block, set a 600 ms
transition, add `autoplay`/`carousel`, drop `aria-label`, delete the `<h1>`, add a fourth inline style.
Expect the checker to name each one. A defect it cannot name is a missing rule, not a passing test.

## 4. Watch the false-negative shape

Lexical checkers cannot judge whether a number *supports* a claim, whether copy is persuasive, or whether
a layout is balanced. Say so in the report: gate = enumerated rules; the remaining judgement is human or
browser-measured.
