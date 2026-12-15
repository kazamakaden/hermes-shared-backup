# Thai vocational workheet conventions (ปวส. / ใบงาน)

Recurring format rules for this course family. Verify each against the actual brief — a new
sheet may change the numbers — but these are the ones graders look for.

## Underlined scenario sheet (ข้อ 1)

This is the row students leave blank because the wording sounds vague; it is only markup on
the scenario the teacher already handed out.

- Reproduce the scenario's own sentences (do not rewrite the story), underlining three classes
  of phrase: **ผู้ใช้ระบบ**, **สิ่งที่ระบบต้องทำ**, **ข้อมูลที่ระบบต้องจำ**.
- Encode each class as underline **plus** its own colour with a legend line at the top:
  น้ำเงิน = ผู้ใช้, แดง = สิ่งที่ระบบต้องทำ, เขียว = ข้อมูลที่ระบบต้องเก็บ. Underline survives
  a photocopy; colour alone does not — ship both.
- Also underline the baked-in constraints (one device per ticket, one technician per job,
  who may cancel, the four statuses) — graders count those as "สิ่งที่ระบบต้องทำ".
- Close the item with the same three groups listed out (3 users / N functions / M data items)
  and a one-line pointer to the FR table; that list is what gets ticked.
- Mechanics for the .docx (run-level `<w:u/>` spans, per-run colour, legend): see the
  `thai-docx-report` skill, section "Annotated worksheets".

## Functional requirements table

- Codes run `FR-01`, `FR-02`, … (zero-padded, not `FR-1`).
- Each row is ONE capability, opening with **"ระบบต้อง…"**, and names who uses it
  ("… — ผู้แจ้ง" / "… — ช่างเทคนิค").
- Minimum count is stated in the sheet (often 8); write 10–11 so a judge who disputes one row
  still sees enough.
- A separate business-rules list (BR-n) is a bonus, not a substitute: the FR table is the
  graded artifact.

## Use case diagram

- All actor groups from the scenario sheet, named verbatim.
- System boundary rectangle with the system name; every FR lands on an oval.
- At least one «include» (some sheets also ask for «extend») — dashed arrow with the label.

## Class diagram

- At least 4 classes, each with attributes **and** data types, plus core methods.
- Every association line carries a name and multiplicity at both ends (`1`, `0..*`);
  "lines without numbers" is an explicit deduction.

## Consistency table (the item students skip)

Three columns: FR code → use case(s) → class(es), then one sentence of conclusion
("FR ครบ 11 ข้อ มี use case รองรับทุกข้อ และทุก use case ใช้คลาสอย่างน้อย 1 คลาส").

## Repository deliverable

- Structure: `src/` (or the layered equivalent), `docs/uml/`, `README.md`, `.gitignore`,
  `.env.example`.
- No `node_modules`, no real `.env` in the tree; repository Public or the grader invited.
- At least 2 commits with meaningful messages (`chore:`, `feat:`, `docs:`).
- Evidence screenshots: `node -v`, `npm -v`, `git --version`, `git log --oneline`.
  The screenshot is only a defect when it fails the brief's own threshold (the brief usually
  says "at least 2 commits"): a log one commit behind the repo still passes. Mention it once,
  then drop it — re-shooting after every later commit is polish, not a deduction.

## Reflection section (สรุปและวิจารณ์ผล)

At least three points: problems hit while designing/installing, how each was fixed, and
strengths plus what to improve in the diagrams and project structure. Name real artifacts
(the state-machine file, the schema layer) instead of generic software-engineering praise.
