# Metrics from a screen photo

For dashboards the user photographs with a phone (Meta/Facebook Professional Dashboard, ad managers, banking apps, POS screens) instead of exporting CSV.

## Why the coordinates break

The image in your context is a downscaled render. The file on disk is much larger — a 1500px-wide render of a 4160x3120 phone photo has a scale factor of ~2.77. Any crop expressed in what you *see* must be multiplied by that factor before it means anything on disk.

```python
from PIL import Image
im = Image.open(path)
print(im.size)          # e.g. (4160, 3120)
scale = im.size[0] / shown_width   # 4160 / 1500 -> 2.77
# a block you see at (340,430)-(690,560) lives at
orig = (340*scale, 430*scale, 690*scale, 560*scale)
```

`vision_analyze(url, region=orig)` crops at original resolution, so small type stays sharp. That is the first tool to reach for, not PIL.

## When the label is still soft

Monitor photos carry moiré and blur that no downscaling can undo. Greyscale + 4x LANCZOS + contrast boost is what makes Thai/Chinese small type legible:

```python
from PIL import Image, ImageEnhance
im = Image.open(p).convert("L")
box = (930, 1380, 1700, 1520)          # ORIGINAL-image coords
c = im.crop(box).resize(((box[2]-box[0])*4, (box[3]-box[1])*4), Image.LANCZOS)
c = ImageEnhance.Contrast(c).enhance(2.2)
c.save("/tmp/label.png")
```

Batch all the crops for one photo in a single terminal call and read them back in one `vision_analyze` batch — one pass, not one call per label.

## What you can and cannot claim

- Readable from a monitor photo: headline numbers, percentage deltas, date ranges, axis gridlines, a hover tooltip's value and date.
- Usually unreadable: the small label under each metric, comment counts, settings chips. Those are exactly the words that decide what a number *means*.
- Report the reading as "I can read A, B, C; the label under D is unreadable", then ask for a real screenshot (`Win+Shift+S`) that the user can attach as a file. Repairing a blurry label from expectation is fabrication.

## Interpretation checklist for a growth dashboard

1. Name the exact view: which dashboard tab, which date range (`30 วันล่าสุด: …`), so the user knows what was measured.
2. Grow the delta: an absurd percentage (`↑4,527%`) means the comparison base was tiny — quote the absolute total and the peak day instead.
3. Locate the spike: read the last few x-axis ticks and the tooltip value to get the peak day's volume.
4. Consequence, not applause: if a conversion metric (followers, engagement, contact clicks) sits at `0` while views explode, say that plainly — reach without capture.
5. End with exactly one question offering 2-3 concrete next artifacts (one-page report, content plan from the spike, drill-down into which post), in the user's language.
