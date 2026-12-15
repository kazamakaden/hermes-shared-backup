# Metrics, rates and screenshot reading

## Reading numbers out of photos of screens

Original-resolution work only — the coordinates you see in the chat thumbnail are not the image's:

```python
from PIL import Image
im = Image.open(path); print(im.size)          # scale = orig_width / displayed_width (~2.2–2.8)
```

Then crop the band you need and enlarge it before reading:

```python
from PIL import Image, ImageEnhance
im = Image.open(path).convert('L')
c = im.crop((x1, y1, x2, y2))                 # original-image coordinates
c = c.resize((c.width * 4, c.height * 4), Image.LANCZOS)
c = ImageEnhance.Contrast(c).enhance(2.0)     # up to 2.2 for grey-on-dark dashboards
c.save('/tmp/crop.png')
```

Read `/tmp/crop.png` with the vision tool. If glyphs are still mush after 4x, they will not resolve — say
so instead of guessing. Ask for `Win+Shift+S` / phone screenshot; the file (not a photo) reads cleanly.

## Thai Facebook Professional Dashboard glossary

| On screen | Meaning |
|---|---|
| การเข้าชม / ยอดดู | views (total, includes repeats) |
| ผู้ชม | unique viewers |
| ยอดดูตามเวลาที่ผ่านไป | cumulative views over time (chart) |
| เนื้อหาหน้าเพจ (dashed line) | views contributed by other page content |
| การมีส่วนร่วม | engagement total |
| ความรู้สึก | reactions |
| จำนวนการคลิก | clicks (photo zoom, link, profile) |
| ความคิดเห็น | comments |
| แชร์ | shares |
| 30 วันล่าสุด | last 30 days window |
| ผู้ติดตาม / การติดตาม | follows |

Metric tiles show a value plus a delta vs the previous period; a `0 –0%` tile next to a huge view count is
a conversion metric that did not move — that is the finding, not a rounding artefact.

## Rates to compute

```
engagement / viewers      # headline quality signal
engagement / views
views / viewers           # >1.5 means repeats, saves, shares
click share of engagement # >70% ⇒ reference/spec card
reactions share, comments share, shares share
implied base              # views / (1 + growth) for any delta-period tile
```

Benchmark bands for organic page posts: engagement 1–3% of viewers is normal, 5–10% is strong,
>15% is exceptional and almost always a spec/reference asset rather than entertainment.

## Content-type decision table

| Signal | Reading | Next move |
|---|---|---|
| Clicks ≥70% of engagement, low reactions | reference card people zoom/save — high buyer intent | series-ify the same asset (10 variants), add contact CTA on the image |
| Reactions + comments dominate | social/entertainment content | repeat the angle, reply to every comment fast |
| Shares high, comments low | useful/relatable, low community | add a question at the end of the caption |
| Views high, viewers low | repeat views by the same people | too narrow for new audience |
| Views high, follows ~0 | consumed but not subscribed | CTA + reason to follow; check the page's other content line |
| One spike day ≥10% of the month | single viral item | find the post, clone the formula within 48h |

## Deliverable skeletons

**Content series plan** — per post: `หัวข้อ` / `ภาพ:` what must be on the artwork incl. the spec numbers /
`แคปชัน:` ready to paste / `CTA:` one line / `ทำไม:` why it earns reach. Close with 3–4 standing rules
(pin the winner, reply within an hour, CTA on every image, keep the proven format).

**1-page report** — สรุปผู้บริหาร (3 bullets, numbers first) → ตารางตัวเลขที่วัดได้ → การวิเคราะห์ →
จุดรั่ว (3) → แผน 4 สัปดาห์ (งานหลัก + KPI per week) → เป้าหมาย 30 วัน → สิ่งที่ต้องวัดทุกสัปดาห์ →
ข้อจำกัดของข้อมูล.
