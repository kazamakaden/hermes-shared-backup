#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""docx -> PDF with WeasyPrint, keeping the document's own structure and house style.

Usage:  python3 docx2pdf.py <src.docx> <dst.pdf>

Why this exists: rebuilding the layout a second time in HTML lets the PDF and the .docx drift
apart. This walks `doc.element.body` in document order, so the PDF is a render of the file the
user edits.

What it does beyond a plain conversion:
  * paragraph style heuristics -> title stack (first 3 bold headings), h2, h3, bullet list, MC cue
  * tables -> real <table> with the first row in <thead> (header repeats when a table breaks)
  * tables with >8 rows get class="long" so they may split across pages instead of jumping whole
  * SARA AM (U+0E33) is decomposed to U+0E4D U+0E32 before rendering, because WeasyPrint emits the
    nikhahit glyph with a garbage ToUnicode entry and Thai text copied out of the PDF comes back
    corrupted

Requires: python-docx, weasyprint, a Thai font installed (fc-list | grep -ci sarabun).

Verify after rendering:
    import pymupdf
    d = pymupdf.open(dst)
    assert d.page_count == expected
    assert '\u02f8' not in ''.join(p.get_text() for p in d)   # no junk mark glyphs
    d[0].get_pixmap(dpi=120).save('/tmp/check.png')            # then look at it
"""
import html
import re
import sys

from docx import Document
from weasyprint import HTML

CSS = """
@page { size: A4; margin: 1.8cm 1.7cm 1.6cm 2.1cm;
        @bottom-center { content: counter(page) " / " counter(pages);
                         font-family: 'Sarabun'; font-size: 10pt; color: #666; } }
body { font-family: 'Sarabun', sans-serif; font-size: 13.5pt; line-height: 1.55; color: #111;
       margin: 0; }
h2 { font-size: 15.5pt; font-weight: bold; color: #7a1010; margin: 16pt 0 6pt;
     border-bottom: 1.2pt solid #7a1010; padding-bottom: 2pt; page-break-after: avoid; }
h3 { font-size: 13.8pt; font-weight: bold; color: #222; margin: 10pt 0 4pt; page-break-after: avoid; }
.title { text-align: center; font-weight: bold; color: #7a1010; margin: 0 0 4pt; }
.title.main { font-size: 19pt; margin-bottom: 6pt; }
.title.sub { font-size: 15pt; }
p  { margin: 0 0 6pt; text-align: left; }
ul { margin: 0 0 8pt 0; padding-left: 16pt; }
li { margin: 0 0 4pt; text-align: left; }
.mc { margin: 0 0 6pt 14pt; text-align: left; }
.who { font-weight: bold; color: #7a1010; }
table { width: 100%; border-collapse: collapse; margin: 8pt 0 10pt; font-size: 12pt;
        break-inside: avoid; page-break-inside: avoid; }
table.long { break-inside: auto; }
thead { display: table-header-group; }
th, td { border: 0.8pt solid #999; padding: 3pt 5pt; text-align: left; vertical-align: top; }
th { background: #FFF2CC; font-weight: bold; }
"""


def esc(t):
    return html.escape(t, quote=False)


def body_parts(doc):
    para_map = {p._p: p for p in doc.paragraphs}
    tbl_map = {t._tbl: t for t in doc.tables}
    parts = []
    for child in doc.element.body.iterchildren():
        if child.tag.endswith('}p'):
            p = para_map.get(child)
            if p is None or not p.text.strip():
                continue
            text = p.text.strip()
            bold = bool(p.runs and p.runs[0].bold)
            size = p.runs[0].font.size.pt if (p.runs and p.runs[0].font.size) else 12
            if bold and size >= 15:
                parts.append('<h2>%s</h2>' % esc(text))
            elif bold and size >= 13.9 and len(text) < 70:
                parts.append('<h3>%s</h3>' % esc(text))
            elif text.startswith('\u2022 '):
                parts.append('<li>%s</li>' % esc(text[2:]))
            elif text.startswith('['):
                m = re.match(r'\[([^\]]+)\]\s*(.*)$', text)
                parts.append('<div class="mc"><span class="who">[%s]</span> %s</div>'
                             % (esc(m.group(1)), esc(m.group(2))))
            else:
                parts.append('<p>%s</p>' % esc(text))
        elif child.tag.endswith('}tbl'):
            t = tbl_map.get(child)
            if t is None:
                continue
            head = '<tr>%s</tr>' % ''.join('<th>%s</th>' % esc(c.text.strip()) for c in t.rows[0].cells)
            rows = []
            for row in t.rows[1:]:
                rows.append('<tr>%s</tr>' % ''.join('<td>%s</td>' % esc(c.text.strip())
                                                    for c in row.cells))
            cls = ' class="long"' if len(t.rows) > 8 else ''
            parts.append('<table%s><thead>%s</thead><tbody>%s</tbody></table>'
                         % (cls, head, ''.join(rows)))
    return parts


def merge_lists(parts):
    merged, buf = [], []
    for chunk in parts:
        if chunk.startswith('<li>'):
            buf.append(chunk)
        else:
            if buf:
                merged.append('<ul>%s</ul>' % ''.join(buf))
                buf = []
            merged.append(chunk)
    if buf:
        merged.append('<ul>%s</ul>' % ''.join(buf))
    return merged


def main(src, dst):
    doc = Document(src)
    merged = merge_lists(body_parts(doc))
    # leading bold headings are the title stack: centred, no rule
    seen = 0
    for i, c in enumerate(merged):
        if c.startswith('<h2>') and seen < 3:
            cls = 'title main' if seen == 0 else 'title sub'
            merged[i] = '<div class="%s">%s</div>' % (cls, c[4:-5])
            seen += 1
    page = ('<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><style>%s</style>'
            '</head><body>%s</body></html>' % (CSS, '\n'.join(merged)))
    page = page.replace('\u0e33', '\u0e4d\u0e32')
    HTML(string=page, base_url='.').write_pdf(dst)
    print('saved', dst)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: python3 docx2pdf.py <src.docx> <dst.pdf>')
    main(sys.argv[1], sys.argv[2])
