# Thai competition fixture sheets — table spec (กีฬาสี / กีฬาภายใน)

Four tables on 2–3 pages, A4 portrait, margins 1.5 cm (usable 18.0 cm wide). Every table: sum of
column widths ≤ 18.0 cm, with `tblLayout=fixed`, `tblW=dxa`, one `gridCol` and `tcW` per column —
see the tiled-card section of SKILL.md for the OOXML shape, since Word refits otherwise.

## Table 1 — ประเภทกีฬาและการแบ่งประเภท (7 columns, 9 rows)

`ที่ 0.9 | ประเภทกีฬา 2.9 | รุ่น/ประเภท 3.2 | จำนวนผู้เล่น 3.5 | รูปแบบ 2.1 | สนาม 2.9 | เวลา 2.5`

Standard event set for a Thai vocational college: ฟุตบอล ๑๑ คน · ฟุตซอล ๕ คน · วอลเลย์บอลในร่ม ๖
คน (ชาย/หญิง) · บาสเกตบอล ๓×๓ ๔ คน (ลง ๓) · เซปักตะกร้อ ๓ + สำรอง ๒ · เปตอง ๓ คน · แบดมินตันคู่ผสม
๒ คน · กรีฑา (วิ่ง ๑๐๐ ม. / ผลัด ๔×๑๐๐ ม.) · **๑ กีฬาพื้นบ้าน** = ชักเย่อ ๑๐ คน (ช ๕ หญ ๕)
น้ำหนักรวมไม่เกิน ๕๕๐ กก. แพ้ ๒ ใน ๓ เกม. Close with an italic note: จำนวนผู้เล่น/รูปแบบเป็นค่า
มาตรฐาน ปรับได้ตามกติกาที่คณะกรรมการกำหนด.

## Table 2 — โครงการจับคู่ (4 columns, 4 rows)

`รอบการแข่งขัน 4.2 | คู่ที่ลงแข่งขัน 4.6 | ผลที่ได้ 5.2 | เวลา 4.0`

4 teams (๔ สี) → รองชนะเลิศ คู่ที่ ๑/๒ → รอบชิงอันดับที่ ๓ (ผู้แพ้ทั้ง
สองคู่) → รอบชิงชนะเลิศ. Under the table, in italics: which events use the bracket, which are
round-robin, and the scoring (แพ้คัดออก: ชนะ ๓ / รอง ๒ / ที่ ๓ ได้ ๑; พบกันหมด: ชนะ ๓ / เสมอ ๑ /
แพ้ ๐ แล้วดูผลต่าง).

**The colour set comes from the user, never from a sample.** Four colours is the common case and
โรงเรียน nearby may run แดง/เขียว/น้ำเงิน/ชมพู, but the school in front of you may have no ชมพู at
all (one runs แดง/เขียว/น้ำเงิน/เหลือง). Ask, or state the assumption in one line and expect the
correction "ไม่มีสี X มีสี Y" — when it lands, replace the colour **everywhere** (header line,
bracket column, schedule rows) and prove it with `text.count('ชื่อสีเก่า') == 0` in the rendered PDF.

## Table 3 — กำหนดเวลาการแข่งขัน (3 columns, 12–13 rows)

`เวลา 2.8 | รายการแข่งขัน 10.9 | สนาม 4.3`

พิธีเปิด + ขบวนพาเหรด ๐๘.๐๐ → รอบรองฯ ๐๘.๓๐–๑๐.๓๐ → รอบชิงที่ ๓ ๑๐.๓๐–๑๒.๐๐ → พัก ๑๒.๐๐ → รอบชิง
ชนะเลิศ ๑๓.๐๐ → กรีฑา ๑๓.๐๐–๑๔.๓๐ → กีฬาพื้นบ้าน ๑๔.๓๐ → ประกาศผล/พิธีปิด ๑๕.๓๐. Every row carries
a venue; a schedule without venues cannot be walked.

## Table 4 — บันทึกผลการแข่งขัน (5 columns)

`ประเภทกีฬา 3.6 | ชนะเลิศ 3.6 | รองชนะเลิศ 3.6 | อันดับที่ ๓ 3.6 | หมายเหตุ 3.6`, one row per event,
cells blank for the referee to fill, then ผู้จัดทำ / ผู้ตรวจสอบ / ผู้อนุมัติ on separate lines with
dotted blanks and a date field each (a single long line wraps mid-word in Word).

## Rules

- Leave the date dotted (`........... เดือน ............... พ.ศ. ๒๕๖๙`) unless the user gave one;
  the fixture sheet is normally prepared before the date is fixed.
- Header row shaded (`FFF2CC`, neutral light yellow — a pink header clashes once the school's
  colours change), bold, centred; body cells 10–11 pt so a 7-column table still reads.
- Tables under ~8 rows: `break-inside: avoid` in the PDF pass. Longer ones: allow the break and
  repeat the header (`<thead>` + `thead { display: table-header-group }`), otherwise the table
  jumps whole to the next page and leaves half a page blank.

## Blank pairing sheet — "ทำตารางจับคู่ ยังไม่ต้องใส่อะไร เอาแค่ตาราง"

The blank form is a separate one-page deliverable, not a page of the fixture document: no event
names, no teams, only the grid and one dotted line for the header fields.

`รอบการแข่งขัน 2.7 | คู่ที่ 1.4 | ทีม/คณะสีที่ ๑ 3.8 | ทีม/คณะสีที่ ๒ 3.8 | เวลา 2.3 | สนาม 2.0 |
ผล/ผู้ชนะ 2.0` (sum 18.0 cm) — 16 empty rows at 1.3 cm, header shaded `FFF2CC`,
`ที่`-style numbering left out because the teacher fills it by hand. Above the table one line:
`ประเภทกีฬา ............ รุ่น ............ วันที่ ......... / ......... / .........`

Mechanics that must both be right or the sheet prints wrong: the .docx rows carry `trHeight`
(atLeast, 1.3 cm) with an NBSP in every cell; the PDF uses `<colgroup>` widths + `td { height:
1.3cm }` + `body { margin: 0 }`. Then measure — `max(y1)` of the page drawings must land inside
`page height − margin` and the page count must be 1. Full rule set: SKILL.md, "Blank fill-in grid
pages".

Offer the two variants the user is likely to want next rather than guessing: a real bracket (สาย
แข่งขัน, 8 or 16 ทีม) or A4 landscape with taller writing rows.
