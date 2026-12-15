---
name: thai-slides-and-reports
description: Use when building Thai PDF reports, decks, speak scripts.
version: 1.1.0
author: Agent Ka
license: MIT
metadata:
  hermes:
    tags: [thai, pdf, pptx, slides, reporting]
    related_skills: [thai-docx-report, pdf, engine-failover]
---

# Thai Reports, Slide Decks and Speak Scripts

## When to Use

- A Thai class/work assignment needs a finished PDF report, a 16:9 deck, or a per-speaker script.
- Any deliverable that must carry Thai text, charts and numbers the owner will present or submit.

## Toolchain (verify once per sandbox)

Packages that make this possible (already installed here):

```
pip install weasyprint pymupdf python-pptx          # HTML->PDF, PDF->PNG, PPTX
apt-get install -y libreoffice-impress              # render PPTX -> PDF for REAL visual check
mkdir -p /usr/share/fonts/truetype/sarabun && cp /root/fonts/*.ttf $_ && fc-cache -f
```

`fc-list | grep -ci thai` must return >0 or every Thai glyph renders as tofu. If no Sarabun is on the box,
fetch it on demand (the `-L` matters — the raw URL answers a 302):

```bash
curl -sSL -o /tmp/Sarabun-Regular.ttf https://github.com/google/fonts/raw/main/ofl/sarabun/Sarabun-Regular.ttf
curl -sSL -o /tmp/Sarabun-Bold.ttf    https://github.com/google/fonts/raw/main/ofl/sarabun/Sarabun-Bold.ttf
```

The TLWG family (`/usr/share/fonts/truetype/tlwg/`, e.g. Waree, Kinnari, Laksaman) is usually already
installed and renders Thai correctly if the download is unavailable. Render from the CLI with
`weasyprint -e utf-8 in.html out.pdf` when you do not need the Python API.

## Pipeline

1. **HTML template with print CSS** (`@page` A4, running headers via `@top-left`, page numbers via
   `counter(page)`) → `weasyprint.HTML(string=...).write_pdf()`. Put `@font-face` on
   `file:///root/fonts/Sarabun-Regular.ttf` + `-Bold.ttf`; Sarabun reads well at 11pt and is free.
2. **Charts as inline SVG** built by hand in Python (no matplotlib needed): bars/lines from data lists, colour
   constants at the top of one `charts.py` shared by report and deck so the numbers never drift.
3. **Rasterise charts for the deck** by rendering the SVG inside a WeasyPrint page and pulling a pixmap
   (`pymupdf`) at 300 dpi — see pitfall 1.
4. **Verify every page by looking at it**: `pymupdf` → PNG per page → vision check for tofu, overflow, overlap.
   Never ship a generated PDF/deck you have not rendered and looked at.
5. **Deck**: `python-pptx`, 13.333×7.5 in, one textbox/shape helper pair, then strip theme effects so nothing
   carries a drop shadow (`for st in sh._element.findall(STYLE): sh._element.remove(st)` where `STYLE` is the
   `p:style` qname). Rebuild → `soffice --headless --convert-to pdf` → PNG per slide → look at it.
6. **Speak scripts**: one PDF per speaker, one A4 page each, 12.5–13 pt body, timestamps in a badge, stage
   directions in italic above each block, plus 3 likely Q&A and a pre-stage checklist.

## Timing a Thai script

- Budget with **characters, not words** — Thai has no spaces, so `len(text.split())` undercounts ~3×.
- Clear presentational Thai ≈ **8 chars/second** (~480 chars/minute). A 3-minute group talk =
  ~1450 chars split across the speakers; measure each block and trim until the total fits.
- Vary speaker slots (60/55/62 s) rather than equal thirds; the opener needs the slack.

## Pitfalls

1. **cairosvg writes blank PNGs from these SVGs.** The root `<svg style="width:100%;height:auto">` wins over
   any injected `width`/`height` and the raster comes out empty (identical ~7 KB files = tell-tale). Do not debug
   it — render through WeasyPrint + pymupdf instead, which is the same engine that already draws the report.
2. **PowerPoint animations are not in python-pptx.** Inject raw XML: append `<p:transition>` **then**
   `<p:timing>` to `slide._element` (schema order is `cSld → clrMapOvr → transition → timing`; wrong order can
   trigger a repair prompt). Each click group is a `<p:par>` wrapping a `clickEffect`; extra shapes in the same
   card use `withEffect` with a small delay so one click reveals the whole card. Verify: every slide XML parses,
   `p:cTn` ids unique, order check passes, and `soffice` still converts the file.
3. **Animation grouping needs an anchor rule or you get 20+ clicks per slide.** Treat only AUTO_SHAPE
   backgrounds above ~0.75 in² as containers, assign each textbox to the smallest container holding its centre,
   then merge every group whose bottom sits above the content start (~1.95 in) into one header click (skip
   pictures, or the chart disappears into the header). Target 4–8 clicks per slide.
4. **Canva blocks datacentre IPs.** `canva.com` home may load while `/login`, `/th_th/login` and
   `/folder/uploads` all sit on a Cloudflare "We'll have you designing again soon" wall — a login link is
   useless from the sandbox, and the owner cannot type into a headless container. Deliver `.pptx` (imports with
   editable text) + single-file `.html` deck + PDF, and say plainly that the upload is a 3-click job on their
   own machine.
5. **A single-file offline HTML deck** is the safest thing to hand a presenter: base64 the font and every chart,
   `@font-face` with `data:font/ttf;base64`, scale the 1280×720 stage to the viewport, and support `F` for
   fullscreen plus click-left/right navigation.
6. **ThaiLLM (`bin/thaillm.py`, free) is a usable copy-editor but not an editor you trust blind.** It keeps
   figures and reorders clauses well; verify by comparing the digit multiset before/after, and never let it touch
   tables or chart labels. Endpoint and the `User-Agent: curl` requirement are in `engine-failover`.
7. **Numbers rule.** Every figure must trace to a fetched source or an arithmetic step written down in the
   deliverable (an appendix "วิธีคำนวณ"). Re-check that a language-polish pass changed no digit:
   `Counter(re.findall(r"\d+(?:[.,]\d+)*", text))` before vs after.
8. **Long tables lose their header across a page break.** WeasyPrint happily puts the `<th>` row at the foot of
   one page and the body on the next. Add `table { page-break-inside: avoid; }` plus
   `h1, h2, .q { page-break-after: avoid; }` (`.q` = a question/quote block) so a heading never sits alone at a
   page end, then check the rendered PNG — the HTML looks fine either way.
9. **A deliverable that needs a screenshot you cannot take gets a labelled slot, never a fabricated image.**
   When the evidence has to come from software the agent cannot run (Packet Tracer, a proctor's portal, a
   phone), put a dashed placeholder box in the layout that names the exact command and what must be visible
   (`แปะภาพหน้าจอ: SW2# show spanning-tree`, "ต้องเห็นบรรทัด Interface Role Sts"), fill the surrounding
   answers so the document is 95% done, and offer to embed the user's screenshots into a final copy. Write the
   values you expect, flag them as "ตรวจกับภาพจริงอีกครั้ง", and say plainly in chat that the capture is theirs
   to make — inventing terminal output or a screenshot is the one thing that turns a homework favour into
   misconduct. If the user answers "I can't do it, put it yourself", the furthest you may go is a monospace
   block labelled `ผลลัพธ์คำสั่ง` (the values derived from the delivered config) in place of the dashed box,
   with the reply saying it is text and not a screenshot, and the offer to paste their own photo still open.
10. **Thai text pulled back out of a WeasyPrint PDF shows broken ำ** (`คำตอบ` → `ค˸าตอบ`). That is an extraction
   artifact, not a rendering fault: judge Thai from the page image (`get_pixmap` → vision), never from
   `page.get_text()`. Only treat it as a real bug if the tofu/offset is visible in the PNG.
