# 5-minute class-talk deck blueprint (16:9, Thai, python-pptx)

Reusable skeleton for "นำเสนอ N นาที" from a YouTube video / an article: 12 slides, one idea per slide,
presentable straight from the exported PDF and editable as `.pptx`.

## Canvas and shared geometry (inches)

- Slide 13.333 × 7.5. Background: light `#F4F7FB`; navy `#12324F` for title/closing slides.
- Palette: navy `#12324F`, blue `#2F5D8A`, gold `#E0A93B`, green `#2E7D5B`, line `#D7E2EC`, muted `#5A7389`.
- `title_bar(num=)`: badge 0.55/0.48, 0.78×0.78, white 26 pt bold on blue; title 30 pt bold at x 1.5 y 0.42;
  subtitle 15 pt muted at y **1.08** (1.02 collides with the 30 pt descenders). Without a badge: title at 0.55/0.45,
  sub at 1.13.
- `footer()`: 10 pt muted at y 7.03 — left `ชื่อเรื่อง · แหล่งที่มา`, right `n / total`.
- Per-item slide: bullets x 0.65 y 1.9 w 6.3, 17.5 pt, gap 16 pt; right card 7.25→12.75 (w 5.5), y 1.85→6.05,
  header band 0.62 in 15 pt white bold, body 17 pt navy 1.3 line spacing; bottom gold note bar
  0.65→12.75, y 6.15 h 0.62, 14.5 pt bold.
- Bullet helper: one textbox per item (lead bold navy + rest slate `#2C3E50`, prefixed `▪  ` in blue), height from
  `lines = ceil(len/cpl)` with `cpl = w*96/(size*1.333*0.55)*0.92` — keeps the gold note bar from being overlapped.

## 12-slide skeleton

1. **Title** — navy; 50 pt title + gold `7 เลเวล` style hook; subtitle 22 pt; gold rule; source line (channel +
   length); `ชื่อผู้พูด: ______`; decorative N-bar staircase bottom-right.
2. **Hook question** — “ตอนนี้คุณใช้ AI อยู่เลเวลไหน?” 40 pt; N cards with a blue number band + name + sub-label
   (one line each); white strip at the bottom with the exact sentence to say to the room.
3. **Overview diagram** — stair with height `1.35 + 0.45*i`, step width 1.62, number in a circle, name 13.5 pt
   bold, sub 10.5 pt, and a gold arrow + one-line progression caption under the stair.
4–10. **One slide per item** — badge number, title `เลเวล k — Name`, tagline, 3 bullets (`ใช้/ได้/ข้อจำกัด` or
   `ปัญหา/ทำอะไร/ผลลัพธ์`), right card = 3-line flow + pinned italic quote, bottom bar = the sentence that lands.
11. **N takeaway cards** — 3 cards, coloured top rule + numbered circle + English kicker + Thai head + 2 bullets;
   navy summary bar at the bottom ("จำสั้น ๆ: …").
12. **Closing** — navy; big question back to the audience; N recap chips; gold rule; `ขอบคุณครับ` + source line.

## Defects the first render always has — check each

- Subtitle touching the 30 pt title (see y offsets above).
- 2-line chips mis-centred because of `\n` inside one run.
- Card body ending at 60 % of the card height (pin the quote block to the base).
- Org-chart drop lines missing the box centres, or the bus line striking through the parent box.
- Narrow stair steps clipping a two-word label (`Team of Agents` → `ทีมเอเจนต์`).
- Leftover non-Thai tokens pulled into the copy — run `scripts/check_thai_script.py` on the build file.
