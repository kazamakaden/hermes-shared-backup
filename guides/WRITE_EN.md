# WRITE_EN — rules for writing English in our work
_Use with `spec/HOUSE_RULES.md` §6 (Deliverables) · updated 16 Nov 2026_

## 1) Five core rules
1. **One idea per sentence.** If a sentence needs a comma list of three clauses, split it.
2. **Active voice, present tense for facts.** "The script writes the file", not "the file is written by the script".
3. **Every number needs a source.** If it was not measured or cited, delete it.
4. **No superlatives without data.** "fastest", "best", "world-class" only with a number beside them.
5. **Say what the reader must do next** in the last line.

## 2) Banned words (AI-isms) → use instead
| Don't write | Write |
|---|---|
| delve into | look at / check |
| leverage | use |
| robust, seamless, cutting-edge | say what it actually does |
| unlock, elevate, supercharge | improve by <number> |
| in today's fast-paced world | (delete) |
| it is important to note that | (delete) |
| comprehensive solution | <list the parts> |
| game-changing | <measured result> |

## 3) Typography and mechanics
- **Numbers:** 1,234 · ฿500 · 2.5 s · 3 files · 67/67 cases
- **Dates:** 16 Nov 2026 (no ordinal). Times: 08:30 ICT. Ranges: 1–2 days (en dash).
- **Units always, with the base:** "300 requests/day", not "300".
- **Oxford comma:** use it consistently in lists of three or more.
- **No space before** , . : ; ! ? — one space after.
- **Quotes:** "double" for UI labels and titles; code and file paths in `backticks`.
- **Brands keep their casing:** fastwork · LINE · DeepSeek · Groq · GitHub · macOS.

## 4) Thai-speaker pitfalls (fix these)
1. **Dropped subject/article:** "Testing already done" → "I tested it" / "The test is done".
2. **Topic-comment order:** "For me, it is good" → "It works well for my use".
3. **Overusing "already" / "quite" / "very":** cut them; use a number instead.
4. **"The" before general plurals:** "The dogs need food" (specific) vs "Dogs need food" (general).
5. **Verb + noun doubling:** "do a checking" → "check"; "make an improvement" → "improve".
6. **Polite filler:** "please kindly be informed" → "Note that…".
7. **Counting nouns:** "informations", "feedbacks", "equipments" → uncountable; use "a piece of…".
8. **Prepositions:** "discuss about" → "discuss"; "explain me" → "explain to me".

## 5) Structure of a work message
1. **Result first** (one line: what happened).
2. **Evidence** (numbers, file paths, command output).
3. **What is still open** (blockers, decisions needed).
4. **Next action** (who does what, by when).

## 6) Tone
- Client-facing: warm, plain, no hype. Promise what is measured, not what is hoped.
- Internal: blunt. Limitation before benefit. No apology padding — say what will be fixed and when.
- Never write "guaranteed", "risk-free", "100% accurate" without a test that proves it.

## 7) Before you send
1. `bash bin/gate.sh --file <file> --nums <allowed>` must print `GATE: PASS` (numbers + Thai filler words).
2. Read it aloud; every sentence you stumble on gets rewritten.
3. Re-check names, numbers and file paths against the source once.
4. End with: did / got / stuck / next.

## 8) Wrong → right
- ❌ "We have successfully implemented a comprehensive solution to leverage AI." → ✅ "We added an AI check that runs in 2 s per file."
- ❌ "The system is very fast and reliable." → ✅ "The check runs 67/67 cases in 18 s."
- ❌ "Please kindly find the attached report." → ✅ "The report is at `research/x.report.md`."
- ❌ "No problems were found during testing." → ✅ "3 runs, 0 errors."
- ❌ "It should probably work." → ✅ "It worked on 2 of 3 cases; the third fails on empty input."
