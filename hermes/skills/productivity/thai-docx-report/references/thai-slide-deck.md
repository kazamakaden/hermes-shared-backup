# Thai slide deck from the same spec

Output shape: `python-pptx` builds the editable deck, LibreOffice renders it for verification,
PyMuPDF exports the PNG pages, and a generated HTML file gives a presentation that cannot fail
in the room. All three come from one content module so numbers never drift between them.

## 1. Geometry and helpers

```python
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
```

Three helpers carry the whole deck:

- `box(s, l, t, w, h, fill, line)` — rounded rectangle, `adjustments[0] = 0.06` for the radius,
  `word_wrap` on, `shadow.inherit = False`.
- `text(s, l, t, w, h, lines)` — one textbox, one paragraph per tuple
  `(txt, size, bold, color, space_after)`; set left/right/top/bottom margins to 0.
- `head(s, no, title, kicker)` — numbered badge + title + rule; returns the y where content starts,
  so every slide's content block is positioned relative to its own header instead of by hand.

Plus `kpi(s, l, t, w, h, value, caption)` for the number cards: white card, 4 pt top bar in the
accent colour, 30 pt value, 11 pt grey caption.

## 2. Kill the theme styles (shadows)

`shape.shadow.inherit = False` is not enough — `add_shape` also writes a `<p:style>` element whose
`effectRef` re-applies the theme shadow. Strip it on every shape in one pass before `save`:

```python
STYLE = "{http://schemas.openxmlformats.org/presentationml/2006/main}style"
for sl in prs.slides:
    for sh in sl.shapes:
        for st in sh._element.findall(STYLE):
            sh._element.remove(st)
```

## 3. Content budget per slide

For an 8-minute talk: **10 slides**, one idea each, ≤6 lines of body text, one number that is
larger than everything else.

Working order that survived review: cover (title + members + เลขที่ + ชั้น + deadline) → three
opening questions with the answers on the same slide → why it concerns the audience (3 KPI cards)
→ core concept + worked example → cost chapter (chart + side panel) → evidence chapter (chart +
fact box + source line) → the counter-evidence slide (big red numbers) → the audience's own
calculation (chart) → how to start in 3 steps + risks → summary with three numbers and one
action.

Two habits worth keeping:

- **Every chart slide gets a one-line takeaway strip** at the bottom (white card, 12.5 pt bold).
  It is what the speaker reads when the slide appears, and it removes the "empty lower third"
  that makes a deck look unfinished.
- **Put the source line on the slide** that carries a borrowed figure (`ที่มา: … (วันที่)`); the
  report's full reference list is not on the projector.

## 4. Verify

```bash
python3 build_pptx.py
soffice --headless --convert-to pdf --outdir . deck.pptx
python3 - <<'PY'
import pymupdf
 d = pymupdf.open("deck.pdf")
PY
```

Render every page at 90–100 dpi and look at it. What this catches that the XML cannot: a Thai
label wrapping into its neighbour, two side boxes of unequal height, a chart pasted narrower than
its column (leaving a hole at the bottom), and a big-number label overlapping a bar.

Label collisions come from the *raster* size, not the deck: a chart laid out for a 660 px-wide
report column gets squeezed to ~300 pt on a slide, so labels that cleared each other in the PDF
overlap here. Fix at the chart source (shorter labels, legend above the plot) or move the note
into the slide caption.

## 5. PNG pages + zip

```python
for i in range(doc.page_count):
    doc[i].get_pixmap(dpi=150).save(f"slides/slide-{i+1:02d}.png")
```

Zip them as `slides_png.zip`. Purpose: a hosted design tool that reflows an imported .pptx can be
bypassed by dropping each PNG in as a full-bleed background.

## 6. Single-file offline HTML deck (the one that cannot fail)

The room's PC may have no internet, an unknown browser, or a login wall. One HTML file with the
font and the charts embedded as base64 removes all three variables:

```python
b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
css = """
@font-face{font-family:S;src:url(data:font/ttf;base64,%s) format('truetype');font-weight:400}
@font-face{font-family:S;src:url(data:font/ttf;base64,%s) format('truetype');font-weight:700}
html,body{height:100%%;background:#0b2b34;overflow:hidden}
.slide{position:absolute;width:1280px;height:720px;display:none}
.slide.on{display:flex}
""" % (b64(font_regular), b64(font_bold))
```

- Escape every literal `%` as `%%` when the CSS goes through `%`-formatting — a stray
  `width:100%` is the usual `TypeError: not enough arguments for format string`.
- Scale the fixed 1280×720 slide to the viewport (`transform: scale(min(w/1300, h/740))`) instead
  of using responsive CSS; a deck must keep its exact proportions on any projector.
- Keys: `←/→/Space/PageDown` next, `Backspace` previous, `Home`/`End` to jump, `F` for
  `requestFullscreen()`. Click left quarter = back, rest = forward.
- Print CSS (`@media print`) that shows every slide with `page-break-after: always` turns the same
  file into a handout: open → Ctrl+P → save as PDF.
- Verify it the way the audience will see it: open the file over `file://` in the browser
  harness, screenshot slide 1 and the chart slides, and look.

## 7. What to say when the user asks for Canva

Ship the three artifacts, then give at most three steps: `Create a design → Presentation (16:9)`
→ `Uploads → Upload files → deck.pptx` → (fallback) place the PNGs as backgrounds. If the hosted
tool is reachable only behind an account you cannot use, say so once, plainly, name the artifact
to open instead, and do not turn it into a blocker for the deliverable.
