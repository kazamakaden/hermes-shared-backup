# Order header — the block every dispatch starts with

Kamin's requirement: every coding and research order carries the same header, so that any seat (and any
future session) understands the job on first read, and so the answer comes back in one predictable shape.
Two variants, one grammar. Copy the block, fill the values, keep the field names.

## 1) CODE order

```
TYPE:    code
SEAT:    CODER | WORKER | SANDBOX       (who executes)
VOICE:   pikewise | default             (optional persona line)
JOB:     <artifact: file, patch, test suite — never "explain how to">
INPUT:   <paths / repo / order refs the seat may read>
FACTS:   <whitelist of specs, limits, API names — nothing outside this list may be invented>
DONE:    <measurable pass: tests that must pass, counts, exit code>
OUTPUT:  fenced blocks, first = module, second = test   (parseable, no prose)
REPORT:  files written, checks run with numbers, what could not be done, claims needing measurement
CAP:     <rounds or wall seconds>
```

## 2) RESEARCH order

```
TYPE:    research
SEAT:    RESEARCHER (Minto)              PLANNER curates the digest
VOICE:   minto | default
JOB:     <question set, numbered — 1..5 max, each answerable from the digest>
INPUT:   research/<slug>.digest.md  (<n> sources, curated URLs)
FACTS:   cite source URL or arXiv id for every claim; "ไม่พบข้อมูลใน digest" when absent
DONE:    every question answered or explicitly marked missing; conflicts between sources named
OUTPUT:  Thai report, heading per question, closing section "สิ่งที่ยังไม่ยืนยัน"
REPORT:  engine=<name>, char/line counts, source count, gaps
CAP:     <timeout seconds>
```

## 3) Report-back contract (what "them talking" means)

Every seat returns the same four lines, so the leader can compare without re-reading the whole answer:

```
DID:      <artifact or answer, one line>
CHECKED:  <numbers: tests passed, sources cited, counts>
MISSING:  <what was not done / not found / not measurable>
VERDICT:  OK | CHANGES <one-line reason>
```

Rules that make the header useful rather than decorative:

- **FACTS is a whitelist, not advice.** A seat told only "don't invent things" invents anyway; a seat given
  `FACTS:` and told "ห้ามเพิ่มข้อเท็จจริงใหม่" does not. Anything outside the list is written `[ต้องวัด]`.
- **DONE must be checkable without asking the model.** test counts, file existence, source URLs, exit codes.
- **OUTPUT fixes the parse shape** so the grader never has to guess which block is the deliverable.
- **REPORT includes what is missing** — a seat that reports only success hides the gaps the leader must fill.
- The leader's own answer never restates the whole transcript: decision gate, the ORDERs that reach it, and
  the evidence line from each seat's REPORT.

## 4) Why the header beats the persona (measured on this stack, $0)

2×2 design (role × header, two repeats per cell, four seats, two difficulty levels = 72 calls). Level 1 asked for a
plain `ZeroDivisionError`; Level 2 for a mutable-default `tags=[]` bug that leaks state between calls.

| Arm | FORMAT obey L1 | FORMAT obey L2 | Bug found L1 | Bug found L2 | reply chars |
|---|---|---|---|---|---|
| nothing | 75% | 75% | 100% | 100% | 554 / 559 |
| role only | **50%** | **43%** | 100% | 100% | 620 / 743 |
| header only | **100%** | **86%** | 100% | 100% | 550 / 888 |
| role + header | 71% | 71% | 100% | 86% | 746 / 739 |

Operating rules this bought:

- **The header, not the persona, is what makes seats obey shape.** Header-only was the best arm at both levels and
  never cost accuracy; a persona alone scored *below* giving no instruction at all, because the model spends the
  budget on voice and expansion instead of the format.
- **ROLE stays one line inside the header** — a paragraph of biography buys nothing and once dropped a bug.
- **Restate `FORMAT` as the last line of the order.** It is the first field that collapses when a role is present.
- **Keep personas out of checking/review passes**; use them for writing and voice work.
- **Accuracy is not separable at these sizes** (everything found both bugs) — report a ceiling effect and propose a
  harder task (multi-file with a hidden constraint) instead of ranking seats on it.
- **Rows that 429 or time out are "not measured", never ❌.** Gemini's 20-requests/day free tier took out eight calls
  mid-sweep; excluding them is what kept the comparison valid.

Reruns: `bin/order_vs_noorder.py` (level 1) and `bin/order_vs_noorder2.py` (level 2); logs land in
`logs/order_vs_noorder*.md` with every prompt and reply.
