"""Build + verify a tiled Thai card sheet (บัตรเข้าร่วมกิจกรรม) that must fit A4.

Why this exists: python-docx's `cell.width` is ignored by Word unless the table is pinned
(`tblLayout=fixed` + `tblW=dxa` + one gridCol per column), and Thai runs honour `w:szCs`
rather than `w:sz`. Both bugs surface as "the table runs off the paper".

Usage:
    from card_sheet import build_card_sheet, verify_fit
    build_card_sheet('/shared/out/cards.docx',
                     lines=['บัตรเข้าร่วมกิจกรรม',
                            'วันคล้ายวันพระบรมราชสมภพ',
                            'ของพระบาทสมเด็จพระบรมชนกาธิเบศร',
                            'มหาภูมิพลอดุลยเดชมหาราช บรมนาถบพิตร',
                            '๕ ธันวาคม ๒๕๖๙'],
                     cols_cm=[6.6, 6.6, 6.6], rows=12, row_h_cm=2.1, font_pt=8)
    # soffice --headless --convert-to pdf --outdir <dir> <docx>
    print(verify_fit(pdf_path, rows=12, cols=3, lines=len(lines)))  # [] == clean

Split long phrases into balanced lines yourself: Thai royal titles carry no break
opportunities, so a too-wide line is clipped at the cell border instead of wrapping.
"""

from docx import Document
from docx.enum.table import WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

PAGE_CM = (21.0, 29.7)      # A4
MARGIN_CM = 0.5


def _tw(cm):
    return int(round(cm / 2.54 * 1440))


def _put(parent, tag, **attrs):
    el = parent.find(qn(tag))
    if el is None:
        el = parent.makeelement(qn(tag), {})
        parent.append(el)
    for k, v in attrs.items():
        el.set(qn('w:' + k), str(v))
    return el


def _style_run(run, font, pt):
    run.bold = True
    run.font.name = font
    rPr = run._element.get_or_add_rPr()
    rf = rPr.get_or_add_rFonts()
    for attr in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(attr), font)
    for tag in ('w:sz', 'w:szCs'):          # Thai is complex script: szCs decides
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {})
            rPr.append(el)
        el.set(qn('w:val'), str(int(pt * 2)))


def build_card_sheet(out, lines, cols_cm, rows, row_h_cm, font_pt,
                     font='Sarabun', pad_pt=2, cell_mar_tw=68, border_sz='4'):
    """Write the sheet. border_sz is in eighths of a point ('4' = 0.5 pt)."""
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(PAGE_CM[0]), Cm(PAGE_CM[1])
    sec.top_margin = sec.bottom_margin = Cm(MARGIN_CM)
    sec.left_margin = sec.right_margin = Cm(MARGIN_CM)

    normal = doc.styles['Normal']
    normal.font.name = font
    normal.font.size = Pt(font_pt)
    npr = normal.element.get_or_add_rPr()
    nrf = npr.get_or_add_rFonts()
    for attr in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        nrf.set(qn(attr), font)
    _put(npr, 'w:szCs', val=str(int(font_pt * 2)))
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.line_spacing = 1.0

    tbl = doc.add_table(rows=rows, cols=len(cols_cm))
    tbl.style = 'Table Grid'
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr

    borders = tblPr.makeelement(qn('w:tblBorders'), {})
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = borders.makeelement(qn('w:' + edge), {})
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), border_sz)
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), 'auto')
        borders.append(el)
    tblPr.append(borders)

    _put(tblPr, 'w:tblW', w=sum(_tw(c) for c in cols_cm), type='dxa')
    _put(tblPr, 'w:tblLayout', type='fixed')     # Word ignores tcW without this
    _put(tblPr, 'w:tblInd', w=cell_mar_tw, type='dxa')   # cancels LO's left shift
    mar = _put(tblPr, 'w:tblCellMar')
    for side, val in (('top', 0), ('left', cell_mar_tw),
                      ('bottom', 0), ('right', cell_mar_tw)):
        el = mar.find(qn('w:' + side))
        if el is None:
            el = mar.makeelement(qn('w:' + side), {})
            mar.append(el)
        el.set(qn('w:w'), str(val))
        el.set(qn('w:type'), 'dxa')

    grid = tbl._tbl.find(qn('w:tblGrid'))
    for gc, c in zip(grid.findall(qn('w:gridCol')), cols_cm):
        gc.set(qn('w:w'), str(_tw(c)))

    for row in tbl.rows:
        row.height = Cm(row_h_cm)
        row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        for i, cell in enumerate(row.cells):
            cell.width = Cm(cols_cm[i])
            cell._tc.remove(cell.paragraphs[0]._p)
            for n, line in enumerate(lines):
                p = cell.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pf = p.paragraph_format
                pf.line_spacing = 1.0
                pf.space_before = Pt(pad_pt) if n == 0 else Pt(0)
                pf.space_after = Pt(pad_pt) if n == len(lines) - 1 else Pt(0)
                _style_run(p.add_run(line), font, font_pt)

    doc.save(out)
    return out


def verify_fit(pdf_path, rows, cols, lines, tol=2.0, gap_min=2.0):
    """Return a list of problems; [] means the sheet fits and nothing is clipped."""
    import pymupdf

    problems = []
    doc = pymupdf.open(pdf_path)
    if doc.page_count != 1:
        problems.append('spills onto %d pages' % doc.page_count)
    page = doc[0]
    w, h = page.rect.width, page.rect.height

    xs = sorted({round(d['rect'].x0, 1) for d in page.get_drawings() for it in d['items']})
    ys = sorted({round(d['rect'].y0, 1) for d in page.get_drawings()
                 for it in d['items'] if it[0] == 'l'})
    if not xs or not ys:
        return ['no table borders found in the PDF']

    margin = MARGIN_CM / 2.54 * 72
    if xs[-1] > w - margin + tol:
        problems.append('right edge %.1f beyond limit %.1f' % (xs[-1], w - margin))
    if ys[-1] > h - margin + tol:
        problems.append('bottom %.1f beyond limit %.1f' % (ys[-1], h - margin))

    spans = [s for b in page.get_text('dict')['blocks']
             for ln in b.get('lines', []) for s in ln['spans']]
    cards = page.get_text().count(lines[0])
    if cards != rows * cols:
        problems.append('%d cards rendered, expected %d' % (cards, rows * cols))

    for s in spans:
        nxt = [x for x in xs if x > s['bbox'][0] + 2]
        if nxt and min(nxt) - s['bbox'][2] < gap_min:
            problems.append('text %r within %.1f pt of the right border'
                            % (s['text'][:20], min(nxt) - s['bbox'][2]))
            break
    for s in spans:
        bot = s['origin'][1] + 0.25 * s['size']
        for yb in ys:
            if s['origin'][1] < yb < bot - 0.5:
                problems.append('text %r crosses the row border at y=%.1f'
                                % (s['text'][:20], yb))
                break
        else:
            continue
        break
    sizes = sorted({round(s['size'], 1) for s in spans})
    if sizes != [float(lines and 0 or 0)] and len(sizes) > 1:
        problems.append('mixed font sizes %s — szCs probably unset' % sizes)
    return problems
