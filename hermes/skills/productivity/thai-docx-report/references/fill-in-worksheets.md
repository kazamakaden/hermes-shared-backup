# Fill-in worksheets with screenshot frames

For assignments of the shape "ทำตามขั้นตอนในคู่มือ แล้วแคปหน้าจอมาแปะในกรอบว่างด้านล่างขั้นตอนนั้น"
— a graded sheet the learner completes by hand and submits as PDF. The deliverable is a
partly pre-filled document: instructions + answer/record tables + empty paste boxes.

## Rule 0 — get the real worksheet before drafting

The worksheet file is the spec. Never invent step numbering, score weights, or the list of
required screenshots: a guessed sheet looks finished but has to be thrown away and rebuilt.
Order of attempts: the attachment the user just sent → a worksheet already pasted earlier in
chat (`session_search` on a distinctive string such as an IP, course code, or `ใบงาน`) → ask
for it. If you ship a guess anyway, the assumption note goes inside the file in italic, not
only in the chat message.

## Document shape that grades well

1. Title block: course code, unit, assignment name, learner fields (name / student ID / room / date).
2. "วิธีใช้ไฟล์นี้" one-paragraph box: capture shortcut, paste shortcut, no-passwords rule, PDF filename convention.
3. Grading table copied from the rubric (heading, points, what is checked, total + pass mark).
4. One block per worksheet step, in the rubric's order:
   `h2('7.1 <step title verbatim>')` → `para_runs([('ภาพหน้าจอที่ต้องแปะ: ', {bold, color:'C00000'}), (verbatim requirement, {})])` → `frame()`.
   Copy the requirement sentence from the worksheet instead of paraphrasing it; the grader
   checks the image against that sentence.
5. Record tables the learner fills in: values checked vs. minimum spec, per-device IP / result rows.
6. "สรุปและวิจารณ์ผล" section: `h2` per required point (usually 4) + 3–4 ruled `line()`s each,
   plus a bullet list of common problems with fixes to choose from (this is legitimate help —
   the learner still writes what actually happened).
7. Pre-submit checklist as bullets — pass the text alone; `bullet()` already prepends `•`, so
   writing `'□ ...'` yourself renders `• □ ...`.

## Second pass — writing the answers

The same worksheet comes back twice. First "make .word for me" = the blank form. Then he
pastes the blank headings ("8.1 … 8.2 …") or the exercise list and says "write for me" /
"go on". Treat that as one job with two channels, not a new document:

- Patch the content tuples in the existing build script (`for head, body in [...]`, the record
  table rows) and re-run it onto the **same** ASCII filename, so he never juggles two versions.
  Never hand-edit the .docx.
- Paste the same text in chat too, in the order and wording of the headings he sent — he copies
  it into a handwritten notebook and submits a photo of that. Discord has no tables: bullets or
  "ต้นทาง → ปลายทาง | ผลจริง | ตรง" lines, never a markdown table.
- Length and voice: 4–6 plain Thai sentences per item, written as a student would write by
  hand. No bullet fragments inside prose, no hedging, no "as an AI".
- Record/result tables get the standard lab outcome filled in — same-VLAN ping passes, cross-VLAN
  fails when there is no L3 gateway, everything passes once SVI + `ip routing` are on — with the
exact console wording it will show (`Reply from …`, `Request timed out`,
  `Destination host unreachable`). Keep the tracert hops consistent with the addressing: a pair
  in the same subnet has no gateway hop, so listing "1: gateway" for it contradicts the table.
  Close the reply with "tell me if your machine differed and I'll fix the table" — the results
  are his to confirm, and a self-contradicting table is the defect a grader spots first.
- Problem/cause/fix answers: pick the real failure modes of that lab and give the command that
  fixes each one (trunk encapsulation order, missing `ip routing`, SVI down, no default gateway,
  first ping lost to ARP). One sentence per problem, name the command.
- Exercise questions: these sheets say "แบบฝึกหัดถามตอบ 5 ข้อ" without listing them. Construct
  the five from the sheet's own objectives and the คู่มือ's "สรุปและวิเคราะห์ผล" prompt
  questions, add them as an appendix with answers, and put an italic note in the file that the
  official list was not supplied — then offer to rewrite if the teacher's list differs. Never
  pretend the questions are the teacher's.

## When the source sheet was converted from PDF

A Thai .docx exported from a PDF/web page arrives with a zero-width space (`U+200B`) wedged
between most Thai characters (`ใบ​งาน​ที่ 1`), list numbering flattened into bare numbers, and
the tab characters stripped. Transcribe it, do not copy it:

```python
clean = lambda t: re.sub(r'[\u200b\u200c\u200d\u2060\ufeff]', '', t)
```

- Clean the whole extracted text once before building any heading. Step titles that still
  carry `U+200B` fail a verbatim comparison against the sheet and paste into Word as words the
  learner cannot search.
- Rebuild numbering explicitly (`'4.1  ...'` with `indent=360`) — the flattened source lost the
  list structure, and `numPr` is not worth hand-writing for a fixed sheet.
- Compare the rebuilt section list against the source extraction by count (sections 1–10, each
  sub-item), because a converted source silently drops a line that looked blank.
- Any address, IP or score that the source sheet does not state stays a dotted blank or an
  italic "ตัวอย่าง" note; a plausible-looking value copied from a generic tutorial is the one
  error a grader will catch.

## Mechanics

- Use `scripts/worksheet_frames.py` (`frame`, `line`) next to `docx_writer.py`.
- One build script per sheet, named for the course and sheet (`build_intervlan_ws.py`), living
  next to the output in `/root/out`; successive passes edit its content lists and re-run it.
- One step that requires two things in the image (topology **and** ping output; saved file
  **and** submission screen) gets two frames labelled `7.6/1`, `7.6/2` — one frame cannot be
  read at the size the box allows.
- Frame height 2600–3400 twips (`hRule="atLeast"`) for console/config windows; the row grows
  when the image is pasted, so err small and let the image size the box.
- Table widths must sum to ≤ 9350 twips: rubric 3500/700/5150, spec-check 2300/1900/3000/2150,
  per-device record 1400/2600/2600/2750.

## QA before sending

- `read_file` the .docx and read the extracted text top to bottom: step numbers, points, and
  pass mark must match the worksheet source.
- Count frames programmatically: `document.xml.count('<w:tbl>')` minus the number of real
  content tables should equal the number of steps (or step-parts) you meant to place.
- Zip + `xml.dom.minidom` every part; scan for stray CJK/Kana/Hangul and invisible marks
  (`[\u200b\u2060\ufeff]`).
- Load the finished file with `python-docx` and print `len(d.tables)`: it must equal content
  tables + frames (e.g. 5 + 13 = 18). A mismatch means a `frame()` call was swallowed by a
  string join, which the text extraction cannot show.
- Thai typo scan on words that share a prefix: `ไม่` vs `ไม`, plus any English word left
  un-translated inside Thai prose (`unprotected`, `installer`) — read the extraction once more
  specifically for these.
- ASCII filename for delivery (`31901-2011-packet-tracer-worksheet.docx`).

## When the user says "do it in Google Docs"

Ship the .docx and give the three-click route: Drive → New → File upload → right-click →
Open with → Google Docs (it converts and stays editable). Offer the OAuth setup only if they
want direct Drive writing; do not stall the deliverable waiting on it. State plainly which
images the learner must capture themselves — the agent cannot screenshot their machine.
