# Thai PDF reports with WeasyPrint

Path that works end-to-end for an A4 Thai report with charts: HTML + CSS → WeasyPrint →
pymupdf render → vision check. Verified with an 13-page Thai assignment report.

## 1. Tooling

```bash
python3 -c "import weasyprint; print(weasyprint.__version__)" || pip install -q weasyprint
ldconfig -p | grep -Ei "pango|cairo"        # libpangocairo must be present
mkdir -p /root/fonts && cd /root/fonts
for f in Regular Bold Italic; do
  curl -sL -O "https://github.com/google/fonts/raw/main/ofl/sarabun/Sarabun-$f.ttf"; done
file /root/fonts/*.ttf                      # must say "TrueType Font data", not HTML
pip install -q pypdf pymupdf                # pypdf = text/page check, pymupdf = page images
```

Sarabun is the safest Thai choice (official Thai government face, full Latin coverage).
If the download returns HTML (redirect page), the `file` check catches it before you render.

## 2. CSS skeleton

```css
@font-face { font-family: "Sarabun"; src: url("file:///root/fonts/Sarabun-Regular.ttf"); font-weight: 400; }
@font-face { font-family: "Sarabun"; src: url("file:///root/fonts/Sarabun-Bold.ttf");    font-weight: 700; }

@page {
  size: A4; margin: 20mm 18mm 18mm 18mm;
  @top-left     { content: "หัวเรื่องย่อ"; font-size: 8.5pt; color: #8a9aa0; }
  @bottom-center{ content: counter(page) " / " counter(pages); font-size: 8.5pt; color: #8a9aa0; }
}
@page :first { margin: 0; @top-left { content: none; } @bottom-center { content: none; } }

body { font-family: "Sarabun"; font-size: 11pt; line-height: 1.62; }
table.d { width: 100%; border-collapse: collapse; page-break-inside: avoid; }
table.d td.num, table.d th.num { text-align: right; font-variant-numeric: tabular-nums; }
figure { page-break-inside: avoid; }
```

- Full-bleed cover: a `.cover` div of `height: 297mm` with an absolutely positioned colour
  band (`position:absolute; top:0; left:0; right:0; height:96mm`) — inside `@page :first`
  with zero margins.
- KPI row without flexbox surprises: `.kpi { display:flex }`, children `flex:1`, one accent
  top border per box. WeasyPrint handles this fine.
- Numbered section heading badge: `<h2><span class="n">6</span>…`, badge sized in mm.

## 3. Charts as inline SVG

Hand-write them; matplotlib is not needed and adds a font problem of its own.

```python
def _svg(body, w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'style="width:100%;height:auto" font-family="Sarabun">{body}</svg>')
```

Rules that came from rendering failures:

- Value axis starts at ~data minimum (e.g. 90,000 for 100k→265k growth), not zero, when the
  message is the *gap* between series.
- Series labels go in a legend block above the plot (two columns is enough for four series).
  End-of-line labels overlap the moment series converge.
- 4 gridlines + tick labels are enough; put the unit (`บาท`, `ปี`, `%`) once, at the axis end.
- Bars: fixed slot width, value printed above the bar, category label under it; a dashed
  reference line (e.g. principal invested) needs its label anchored to the right edge.
- Text sizes 9.5–11 px in a 660-wide viewBox read correctly at A4 full width.

`templates/thai_report_build.py` has all three chart types plus the render step.

## 4. Verify (do not skip)

```python
import pymupdf
d = pymupdf.open(pdf); print(d.page_count)
for i in range(d.page_count):
    d[i].get_pixmap(dpi=100).save(f"p{i+1}.png")
```

Then `vision_analyze` on: the cover, every page with a chart, every page with a wide table,
and the appendix. Ask specifically about Thai vowel/tone-mark drift, tofu boxes, truncated
labels, bars leaving the frame and text overlapping the footer.

Text-level check too: `pypdf.PdfReader(pdf).pages[n].extract_text()` confirms the Thai text
layer is real (copyable), not outlines.

## 5. Content discipline

- **Every number printed by code.** Recompute after any edit; three hand-typed values in one
  draft disagreed with the formulas that produced them.
- **Every number cited.** Section-level source note under each table; a numbered reference
  list with URLs and an access date at the end.
- **Appendix the reader will actually use:** speaking script split by speaker with timestamps,
  and a "how each figure was computed" table. It is what turns a report into a submission.
- **Placeholders stay placeholders.** Group number, member names, แผนกวิชา, date of submission
  are dotted lines; inventing them creates work for the user to undo.

## 6. Delivery

Attach the PDF with `MEDIA:/absolute/path.pdf`. A Thai filename delivers fine; keep a short
ASCII copy alongside if the platform is fussy.
