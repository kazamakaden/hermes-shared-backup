---
name: coursework-submission-review
description: "Produce and check Thai coursework deliverables."
version: 1.3.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [coursework, grading-rubric, review, deliverables, thai]
    category: productivity
    related_skills: [uml-er-diagrams, thai-docx-report, github]
---

# Reviewing coursework against the brief

## When to Use

Use when the user says their assignment is "done" and asks whether it is correct, or asks
what one numbered item even means. The job is a requirement-by-requirement verdict backed by
artifacts — not a summary of what they built.

Also use when the user drops an exercise sheet with no instruction — a `weekN_noM` file list
with the expected output under each item, a lecture deck of example classes, a photo of the
board. The ask is to produce the deliverable: runnable, compiled, verified code back. Kamin
sends these as bare attachments and expects the files, not a discussion of the exercise. See
"Producing exercise code" below.

## Workflow

1. **Read every attached brief first, all of it.** Rubric sheet, scenario sheet, procedure
   sheet. They overlap and sometimes disagree: the scenario sheet owns domain facts (roles,
   statuses, business rules), the procedure sheet owns deliverable format (file names, folder
   structure, commit count). The format requirement wins for format, the scenario for content —
   and say which you followed.
2. **Turn the brief into a numbered checklist, in the brief's own words.** One row per
   deliverable, plus one row per "must" buried in a paragraph ("ใช้ «include» อย่างน้อย 1 แห่ง"
   is a row; so is "ห้ามอัปโหลด node_modules"). The buried clauses are where marks are lost.
3. **Verify each row against the artifact, never against the user's account of it.**
   `git ls-files` and the GitHub API for repo claims (visibility, commit count, tracked files),
   `read_file` for documents, `vision_analyze` for diagram PNGs, and grep the source for the
   enumerations the brief lists. A document saying "private repository" proves nothing.
4. **Report pass/fail per row, evidence first, in the user's language.** Show the real commit
   count, the real actor names, the real status enum. Then list deductions in brief order
   (`❌ ข้อ 1`, `❌ ข้อ 3`) so the highest-value fix comes first.
5. **Answer the "what do I even write here?" items explicitly.** A blank deliverable usually
   means the format was unclear, not that the work is hard: state what the file must contain in
   one or two lines, then offer to produce it.
6. **Fix within the scope the user agreed to, then re-verify from outside.** After committing
   and pushing, confirm on the remote (API or fresh `git ls-files`) rather than trusting the
   push output.

## Scope discipline

- When the user narrows scope ("แก้เฉพาะเอกสาร ไม่แตะโค้ด"), hold it. Do not touch the code
  path even where the design is wrong, and say once, plainly, what now diverges between the
  document and the code so they can decide.
- State the plan in a couple of bullets before a multi-file fix, and stop when the user
  interrupts (`wait` / `hold`) — they steer deliberately and often change scope mid-flight.
- Rewriting is not the default answer to "is this correct?". Review first, then ask.
- **Once the user rules an item acceptable at their grader's bar, drop it.** "git log don't
  mind it, 2 logs pass" closes that thread — repeating the stale-screenshot point after that
  reads as nagging. Note it once, then spend the effort on rows that still fail.

## Fixing what failed

- **Ask once, then hold the authorized scope exactly.** A narrowed scope ("แก้เฉพาะเอกสาร
  ไม่แตะโค้ด") is a boundary: fix the documents, then say in one short paragraph what now
  diverges between document and code so the user can decide. Do not silently "help" by
  touching the model — and when the user later opens the code path ("go do here what
  problem it"), treat that as a fresh, explicit authorization.
- **An enumeration the brief prescribes belongs in the code, not only the document.** Add the
  missing value to the state machine with its transitions and actor permissions, cover it with
  tests (the full happy path AND a skip-step `409`), regenerate the state diagram, and update
  the README in the same change. Keep whatever operational states the code already uses and
  label them in the domain file as "สถานะเสริม" so a grader comparing brief↔code can map the
  four required states at a glance instead of counting eight and marking it wrong.
- **Report the artefact, not the intent.** Quote the real test run ("Tests 12 passed"), the
  pushed SHA, and after `git push` read the file back from `raw.githubusercontent.com` to
  prove the change landed — push output alone is not evidence.
- **When the marker may run the work, hand over something clickable.** Graders and this user
  both judge a running API by poking it, not by reading curl transcripts: leave a base-URL-
  configurable browser console or a one-click deploy link (`local-api-sharing`), and verify the
  live URL and CORS yourself before claiming it works.

## Producing exercise code (weekly homework)

The ask arrives as a bare attachment: a numbered file list (`week4_no1.java` … with the expected
output shown under each item), or a deck of example classes. Produce the files, run them, then
report the real output.

1. **Extract the sheet, then list every item with its exact required output.** `read_file` on the
   PDF returns the text layer; if it is a scan, read it with a vision pass instead of guessing.
   The expected line under each item ("ผลรวมเลขคี่ = xx") is part of the requirement — match its
   wording.
2. **One class per file; file name = public class name = the sheet's numbering**, so a grader can
   map file → item without opening it.
3. **Compile and run every file and quote the real stdout.** Never hand-compute the totals or the
   printed sequence. A sequence that surprises you (a `while` with a `continue` test that prints
   up to `11`, not `10`) is the reason: report what ran, and flag the mismatch with the slide.
4. **Keep the loop form the sheet asked for as live code; park the other variants as commented
   blocks in the same file.** Sheets ask for "while, do-while, for" and graders often accept one;
   comments let the student switch without a rewrite.
5. **Ship one zip plus one output log** (`*_output.txt` from the real run). Nine loose `.java`
   attachments are noise; sources-in-a-zip plus the run log is what gets forwarded to the teacher.
6. **Delete `.class` files and build residue** before zipping.

Pitfalls specific to this:

- **A stray extension in the sheet is not the language.** A homework list headed `week3_no1.jsp`
  inside a Java course is a `.java` exercise — these sheets do carry mixed extensions. Produce the
  course language and say in one line that the `.jsp` is stale; do not ship the odd file silently
  and do not stall the whole delivery on the question.
- **Compile with `-encoding UTF-8`** whenever the source holds Thai text, or the literals break
  the build or print mojibake.
- **A slide that calls a class it never declares needs that class as its own file**
  (`new Test2().work(mark)` → `Test2.java`, compiled together), or the first `javac` fails.
- **Deck/reference examples are not deliverables**: keep them in `examples/` and out of the zip
  handed in unless the user asks for them.

Java toolchain, file layout and the verify loop: `references/java-exercise-delivery.md`.

## Producing worksheet (.docx) deliverables

A Thai ใบงาน attached with a bare "make .word for me" is not a request for an essay answer — it
is a request for the submission form: the sheet rebuilt cleanly with learner fields, one dashed
paste frame per required screenshot, the record tables the student fills, the rubric, and the
pre-submit checklist. Produce that, name the things only the student can do (capture their own
screenshots, save as PDF, upload), and offer a pre-filled variant rather than inventing their
results.

- Act on this default instead of asking which of the two meanings was meant: the fill-in form
  contains the whole sheet, so it is the superset answer.
- Mechanics (writer, `frame()`, table widths, rubric table, QA) live in the `thai-docx-report`
  skill, in its "fill-in worksheets" reference. Do not reimplement them here.
- Keep the sheet's own section numbering and Thai wording; a rebuilt sheet the grader cannot
  tick line-by-line is worse than the ugly PDF-converted original.
- Put reference config/commands (e.g. the Cisco CLI sequence, an IP table) in an appendix marked
  "พิมพ์เองแล้วแคปภาพเอง" with any invented values flagged as ตัวอย่าง — helping is fine, faking
  the student's output is not.

## Answering a question sheet (แนวคำตอบ to handwrite)

"do for me and I'll write it into my paper" means the student handwrites into the notebook:
deliver a clean, print-ready **answer PDF** — not the fill-in form, not chat-only text.

1. Pull the sheet's text layer with `pymupdf` and keep its own numbering, course code and section
   titles in the header; if the text layer is empty it is a scan — read the pages with vision instead.
2. One block per question: the question copied verbatim (copying is itself marked, e.g. 0.5 of the
   2 points), then the answer. Lead with the mechanism and the *why*, then the consequences — these
   sheets mark "ถูกต้องและครบประเด็น", and a bare definition list loses the second point.
3. On a lab sheet the answer must be the explanation **plus the CLI evidence it rests on**
   (`show interfaces status`, `show etherchannel summary`, `show spanning-tree`, …). Graders check
   the commands, and it makes the text read like the student's own lab report.
4. **Any item tied to the student's own evidence gets a blank, never a value.** Items marked ★,
   "จากภาพหน้าจอของตนเอง", or asking for "ชื่อ prompt เฉพาะตัว" must appear as an underscore/red-blank
   table (`Fa0/1 | ____ | ____`, `_____# show …`) with a short "how to read your output" note so they
   can fill it. A filled-in example value — even a technically correct one — scores zero against their
   own screenshot. Name those items explicitly in the reply so they know what to fill.
5. Close with the sheet's own grading note (rubric, เกณฑ์ผ่าน) as a "ก่อนส่ง" line.
6. Pass on the anti-copying warning in one short line: use the content, write it in your own words.
7. Deliver the file and, in chat, the compressed key answer per question (2–4 lines each) so the
   student can check understanding before writing.

PDF mechanics (Sarabun + WeasyPrint, per-page vision check) live in `thai-slides-and-reports`; the
blank-field layout follows the fill-in-form rules in `thai-docx-report`.

## Pitfalls

- **A report's own claims are not evidence.** Re-check the thing it describes; stale
  screenshots (5 commits shown, 7 in the repo) and stale "private" wording are the usual
  leftovers.
- **Format counts as content.** `FR-1` instead of `FR-01`, a missing "ระบบต้อง…" prefix, a
  filename that does not match the brief — all cost marks even when the analysis is right.
- **Enumerations must match the brief one-for-one.** If the scenario names four statuses, a
  model with five different ones is wrong even when each is individually sensible.
- **Cross-check the two diagrams.** A traceability table is usually required; build it
  (requirement → use case → class) instead of asserting consistency in prose.
- Keep the reply in Thai for this user; paragraph-length English is not read.
- **`check_output.py` is a sales-copy gate, not a coursework checker.** Fed HTML it flags CSS values
  (`9.6`, `0.3`) and course codes (`31901`, `2011`); fed the extracted text it still flags the course
  code and legitimate technical superlatives ("เส้นทางที่ดีที่สุด"). Run it on plain text with
  `--nums` and read its flags as noise instead of rewriting correct technical Thai down to a regex.

Course-specific conventions for Thai vocational (ปวส.) workheets — FR table, diagrams,
traceability table, repo deliverable, and the "ขีดเส้นใต้สถานการณ์" sheet students leave
blank: `references/thai-vocational-workheet-rules.md`.

Java homework exercises (compile/verify loop, answer-file shape, zip + run log):
`references/java-exercise-delivery.md`.
