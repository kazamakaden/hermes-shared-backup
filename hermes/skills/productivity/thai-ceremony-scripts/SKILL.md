---
name: thai-ceremony-scripts
description: "Use when writing Thai ceremony scripts from a กำหนดการ."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [thai, ceremony, script, mcs, school, vocational, docx]
---

# Thai institutional ceremony papers (อ่านกำหนดการ → เขียนสคริปต์)

## When to Use

Use when the user sends a photo/PDF of a school or college **กำหนดการ** (วางพานพุ่ม,
วันสำคัญ, ไหว้ครู, ปฐมนิเทศ) and asks any of: "อ่านให้ฟังหน่อย", "ตำแหน่ง X ทำอะไรบ้าง",
"เขียนสคริปต์พิธีกร", "เขียนบทให้ ผอ." — i.e. any Thai institutional ceremony document that
must be turned into something someone reads aloud.

Output shape that has worked: one .docx with four sections — ข้อมูลงาน / สคริปต์พิธีกร (๒ คน) /
คิวและบทของผู้อำนวยการ / ตารางเวลา + checklist — plus the same text as a `.md` companion so it
can be read or copied in chat. Build mechanics (Sarabun `rFonts`, verification by re-extraction)
live in `thai-docx-report`; this skill is the domain procedure.

## Workflow

1. **Transcribe the whole กำหนดการ before writing a line of script.** Read in bands, not full
   pages: `vision_analyze(region=[x1,y1,x2,y2])` per timed block at native resolution. Get the
on-disk size first (PIL) so the crop coordinates map to the original file
   returned crop coordinates are **relative to the crop origin** — add the offset before the next
   crop or you land one line off. The dress-code หมายเหตุ is small print and is where the
   abbreviations the user asks about actually live.
2. **Validate the year against the weekday.** Convert the printed พ.ศ. to ค.ศ. and check the
   stated day: `date -d 2023-12-04 +%A`. A mismatch means one Thai digit was misread
   (๒๕๖๖ / ๒๕๖๘ look identical at low zoom) — re-crop the number, do not guess. Consistency
   across year + weekday + "วันชาติ ๕ ธันวาคม" also tells you whether the document is old.
3. **Resolve every abbreviation by lookup, never from the letters.** Search the quoted token
   plus "ย่อมาจาก" (`"อวท." ย่อมาจาก`) and read one authoritative page. Thai institutional
   acronyms collide badly (อวท. / อพท. / อว.), and the same letters mean different bodies at
   different ministries. Then state the expansion in one line.
4. **Separate the two questions the user asks.** "อ่านให้ฟัง" = timeline + dress code + who
   presides, 3–5 lines. "ตำแหน่ง X ทำอะไรบ้าง" = answer from the **governing ระเบียบ**, and say
   plainly that the กำหนดการ itself only assigns dress and timing, not duties. Getting this wrong
   is the easy failure: the schedule mentions a seat once, in the dress list.
5. **Write the MC script from the document's own order and times.** Two hosts split by function:
   MC1 = commands and sequence, MC2 = invitations and readiness checks. Label every line
   `[พิธีกร ๑] …`, put stage directions in parentheses `(เมื่อประธานถึงจุดยืน)`, and use the
   กำหนดการ's times as section headings (ช่วงที่ ๑ ๐๖.๐๐ / ช่วงที่ ๒ ๐๘.๒๕ …). Pattern and wording:
   `references/ceremony-script-patterns.md`.
6. **Write the ผอ.'s part in three blocks, not one speech**: คิวก่อนพิธี (ตรวจความพร้อม, จุดยืน,
   ลำดับพานพุ่ม) → คิวในพิธี (one bullet per MC cue) → บทกล่าวน้อมรำลึก in a **full version
   (~๓ นาที) and a short version (~๑ นาที)**, because ceremony time gets cut on the day.
   When he asks for the ผอ.'s part **แยกไฟล์**, ship a standalone read-aloud file rather than an
   extract: ๑๕–๑๖ pt body (the main script's ๑๓–๑๔ pt is desk-reading size, the lectern needs
   more), a time on every cue bullet, then ข้อควรระวังในการอ่าน, then the speeches as full
   (~๓ นาที) / short (~๑ นาที) / **๓๐ วินาที**. The 30-second version is also what fills the last
   page — a file whose final page is a third full reads as unfinished.
7. **Ship assumptions in chat, not buried in the file**: which date you used and why, who
   presides (the source doc's name may be last year's), and which segments are year-specific.
   Offer the single swap the user is most likely to want (ผอ. presides instead of รอง ผอ.).
8. **When the real data arrives, patch the builder and rebuild every output.** Follow-ups come as
   raw values (institution, venue, ผอ.'s name) or a one-line wording swap ("เปลี่ยน … เป็น …").
   Edit those strings in the build script, re-run docx → PDF → PNG in one pass, then grep the PDF
   text to prove the old value is gone (`t.count('ชื่อเก่า') == 0`). Never hand-edit the .docx: the
   `.md` twin and the PDF drift from it. Regenerate the `.md` from the rebuilt `.docx` in the same
   pass (`for p in Document(path).paragraphs: ...`, bold short lines → `## `) — it is a derived
   artefact, and a stale twin is what the user reads in chat. Close by naming the fields that changed and the single
   field still unconfirmed (usually the date).

## Pitfalls

- **Never invent quantities or durations.** No "ยืนสงบนิ่ง ๑ นาที", no wreath count, no extra
  step. Where the กำหนดการ is silent write `(เว้นจังหวะตามที่กำหนด)` — a script read aloud that
  contains a made-up number becomes a factual claim in front of the whole school.
- **Flag mourning / year-specific rites instead of copying them forward.** A two-year-old
  กำหนดการ may carry "ยืนสงบนิ่งถวายความอาลัย" for a specific late royal; mark it
  `[ใช้เมื่อยังอยู่ในกำหนดการของปีนั้น]` so the next user deletes it deliberately.
- **Do not quote คำขวัญ/คติพจน์/พระบรมราโชวาท from memory.** OCR of a motto merges the lines
  ("เรียนเพื่อรู้สู่ปฏิบัติมีสมรรถนะ" vs the two-column original). Quote only a passage you read
  in a source this session; otherwise paraphrase the idea.
- **Royal vocabulary is exact, and the closing formula is not decoration.** วางพานพุ่ม, เครื่อง
  ทองน้อย, พระบรมฉายาลักษณ์, ถวายความเคารพ, น้อมรำลึกในพระมหากรุณาธิคุณ; `ด้วยเกล้าด้วยกระหม่อม
  ขอเดชะ` closes a speech addressed to the monarch — it does not belong in the MC's lines.
- **Take the date from the user, not from the calendar.** The old กำหนดการ's date is stale
  (๕ ธันวาคม lands on a weekend some years and the ceremony moves to the Friday), but once he
  states a date — in chat, or on the invitation cards he is printing — that date is authoritative.
  Say the weekday mismatch once ("๕ ธันวาคม ๒๕๖๙ ตรงกับวันเสาร์") and offer the shift, then write
  his date. Never silently "correct" it, and never leave the script and the cards carrying two
  different dates.
- **One document, two languages of detail**: the user wants the *script* usable at the mic, so
  keep the checklist (mic, sound, wreath order, exit order) and the ข้อควรระวัง inline in the
  same file — a script without cues gets improvised on the day.
- **Deliver ASCII filenames** (`script_wreath_5dec_2569.docx`) with a `.md` twin; Thai names
  break attachment delivery, and the .md is what the user reads in chat.

## PDF twin (เมื่อผู้ใช้สั่ง "ทำ pdf")

- **`soffice` ขึ้น "source file could not be loaded" ทุกไฟล์ = sandbox ไม่มี Writer filter** (`libreoffice-core/draw/impress` เท่านั้น) → `apt-get install -y --no-install-recommends libreoffice-writer` แล้ว `soffice --headless -env:UserInstallation=file:///tmp/lohome/lo --convert-to pdf --outdir /shared/out <docx>` ใช้ได้จริง — ไม่ต้องเลี่ยงไป WeasyPrint เพราะเรื่องนี้; WeasyPrint ยังเหมาะเมื่ออยากคุม layout ด้วย CSS
- **สร้าง HTML จาก .docx เดิมเสมอ** (ไล่ `doc.element.body`, map paragraph/table ตามลำดับ) เพื่อไม่ให้เนื้อหา PDF กับ docx เพี้ยนจากกัน
- **สระอำ (U+0E33) แตกใน text layer**: WeasyPrint แยกเป็นนิคหิต+า และ map glyph นิคหิตเป็นตัวขยะ (0x02F8/Ę/Ġ ฯลฯ ตามฟอนต์) → ก่อนเรนเดอร์ให้ `html.replace('\u0e33', '\u0e4d\u0e32')` แล้วตรวจว่า `text.count('\u02f8') == 0`
- **ห้าม `text-align: justify` กับภาษาไทย** — WeasyPrint ยืดช่องว่างระหว่างวลีจนน่าเกลียด ใช้ `left`
- **ตาราง**: ใส่ `break-inside: avoid` เป็นค่าตั้งต้น (กันหัวตารางค้างท้ายหน้า) แต่ตารางที่ยาวเกิน ~๘ แถวต้องปล่อยให้แตกหน้าและทำหัวตารางซ้ำ — ห่อแถวแรกด้วย `<thead>` แล้วใส่ `thead { display: table-header-group; }` ไม่งั้นตารางทั้งตารางกระโดดไปหน้าถัดไป เหลือที่ว่างครึ่งหน้า
- ตรวจด้วยการเรนเดอร์หน้าเป็น PNG (`page.get_pixmap(dpi=120)`) แล้วดูด้วยตา: ตัวอักษรลอย/กล่องสี่เหลี่ยม/ตารางล้น
- แปลง .docx → PDF แบบตรงไปตรงมา (ไม่ต้องคุม CSS เอง) ใช้ `thai-docx-report/scripts/docx2pdf.py <src.docx> <dst.pdf>` — ไล่ `doc.element.body` ตามลำดับ, ทำ `<thead>` ให้ตารางยาวข้ามหน้า, แปลงสระอำก่อนเรนเดอร์

## References

- `references/ceremony-script-patterns.md` — two-host MC split, cue sheet, speech skeleton
  (full + short), wording table, checklist.
- `references/awt-organization.md` — องค์การนักวิชาชีพในอนาคตแห่งประเทศไทย: the two committees,
  every seat with its ระเบียบ-stated duties, and where the regulation PDF actually lives.
