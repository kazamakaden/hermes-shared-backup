# Photo of Thai handwriting → document deliverable

Use when the brief arrives as a phone photo of a notebook / whiteboard / agenda sheet, not as
readable text. The document must be built from what the photo actually says, with the gaps
visible to the user instead of invented.

## 1. Read the photo in bands, not in one shot

`vision_analyze` on the full page downscales to ~1200 px wide, which destroys Thai looped
handwriting. Successive crops at native resolution are the only reliable read:

```python
from PIL import Image
print(Image.open(src).size)          # e.g. 2448x3264 — get real px before cropping
```

- **Check the orientation of the file, not of the chat preview.** The thumbnail in the message
  can arrive rotated while the JPEG on disk is already upright, so crop the original with no
  rotation and read one native-res strip first; only rotate when that strip is visibly sideways
  or mirrored. `rotate(-90)` and `rotate(270)` are the same transform, and a vertical page
  rotated ±90 is *still* vertical — a "still sideways" read does not tell you which way to turn.
  When in doubt, thumbnail all four rotations side by side into one labelled montage
  (`rot0/90/180/270`) and pick the upright tile in a single look instead of re-rotating crops.
- Pass `region=[x1, y1, x2, y2]` in ORIGINAL pixels. Keep the crop **≤1200 px wide** — that is
  what the model receives without further downscaling; wider crops come back blurrier than
  the full page.
- Walk down the page in overlapping horizontal bands (~400–600 px tall), and split wide lines
  into left/right halves. Ask for verbatim characters, ink colour, and which marks are there
  (underline, strike-through, asterisk, circled numbers).
- Note where the camera focused: the sharp side of a hand-held shot is the side to crop first.
- Crop by **text line**, not by an even grid: a fixed row band that ends mid-line slices
  ascenders and vowels off every line in it, and the model then reads garbage from two crops at
  once. Use ~600–700 px tall bands with generous vertical padding and ~150 px overlap between
  left/right halves so each line appears whole in at least one crop.
- **Cap the crop budget at ~6 reads, then ask the owner.** When the handwriting belongs to the
  user (his own meeting notes, his own notebook), one message — "อ่านไม่ออกบางบรรทัด ช่วยสรุป
  หัวข้อสั้น ๆ ให้หน่อย" — beats ten more crops, and it is what he does anyway. Take his summary
  as the author's own reading of his notes, then still flag in the deliverable any word where
  the ink clearly reads otherwise (a month written differently, a different year) and ask which
  he meant; do not silently "fix" his text to match your crop.
- Stop as soon as the marginal return drops. Ten bands is plenty; a line you cannot read stays
  unread in the deliverable (see §3) — re-cropping it five times is the loop this rule prevents.

## 2. Decode the shorthand before drafting

- Struck-through words are cancelled items: omit them from the draft, mention them only in the
transcription table.
- Superscripts like `4/1`, `3.1`, `3.2` are agenda-item numbers the author re-numbered; use the
  final visible numbers.
- Red ink is usually a correction or an added agenda item, blue is the base text — report both
  and tag the source in the transcription table.
- **Thai Buddhist-era shorthand**: "ปี 70" / "ปี 69" means พ.ศ. 2570 / 2569, never 1970.
  Confirm from an explicit full year somewhere else in the note (a date such as
  "15 มกราคม 2570"). With no explicit year in the source, do not guess the decade — put a
  dotted year and list it as a confirmation point.

## 3. Deliver three parts, in this order

1. **ร่างเอกสารจริง** — the agenda/minutes/report laid out properly, with `…………` wherever the
   source is missing data (names, times, seat counts). Dotted blanks read as "form to fill";
   invented values read as facts and get the file thrown out.
2. **ตารางถอดต้นฉบับ** — one row per line: ลำดับ | ข้อความที่อ่านได้ | หมายเหตุ (ink colour,
   "อ่านไม่ชัด", "เลขปีเขียนไม่ครบ"). This is what lets the user verify in one read instead of
   re-reading their own handwriting against your prose.
3. **จุดที่ต้องยืนยัน** — the 3–6 unreadable items, each phrased as a question the user can
   answer in one line, plus the value the draft assumed and why.

Keep the confirmation list and the transcription table in the *file*, not only in chat — the
user forwards the PDF to other people and the chat message does not travel with it.

## 4. Layout notes for agenda-style Thai PDFs

- One `page-break-inside: avoid` wrapper per วาระ (heading + bullets together); otherwise a
  heading strands at the bottom of a page and its bullets start the next one.
- **Never force a page break in front of a signature-only section.** `page-break-before:
  always` on "ลงชื่อ" when that section holds nothing but two ruled lines ships a page with a
  signature and 90 % white — worse than the stranded line it was meant to fix. Keep
  `page-break-before` for sections that carry real content (จุดที่ต้องยืนยัน + ลงชื่อ together);
  for the signature block use plain markup (`display:inline-block` halves, ~8 mm rules,
  small `margin-top`) and tighten body spacing until it sits under the last วาระ on the same
  page. Then render every page and treat any page with less than ~20 % content as a re-flow
  signal, not as "done".
- A4, Sarabun, `h1` centred with a short rule under it reads as an official form; add the
  running head `เอกสารประกอบการประชุม · ปีการศึกษา <พ.ศ.>` on every page but the first.
