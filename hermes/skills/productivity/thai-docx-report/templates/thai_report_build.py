#!/usr/bin/env python3
"""Thai report builder: inline SVG charts -> HTML template -> PDF (WeasyPrint).

Copy next to your template.html, edit main(), run. Requirements:
  pip install weasyprint pymupdf
  Sarabun-Regular/Bold/Italic.ttf in FONT_DIR (see references/thai-pdf-weasyprint.md)

Template uses {{CHART_X}} placeholders on their own line inside <figure>.
"""
import pathlib

FONT_DIR = "/root/fonts"
INK, GREY, GOLD = "#0f3d4a", "#8aa0a7", "#e0a325"
PAL = ["#0f3d4a", "#2e7d84", "#e0a325", "#b8502f"]


def _svg(body, w, h):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
            'style="width:100%%;height:auto" font-family="Sarabun">%s</svg>') % (w, h, body)


def _grid(x0, y0, x1, y1, vmin, vmax, ticks=4, xlabels=None):
    """Horizontal gridlines + right-aligned value labels + baseline."""
    out = []
    for i in range(ticks):
        v = vmin + (vmax - vmin) * i / (ticks - 1)
        y = y1 - (y1 - y0) * i / (ticks - 1)
        out.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e4ecee"/>' % (x0, y, x1, y))
        out.append('<text x="%d" y="%.1f" font-size="9.5" fill="%s" text-anchor="end">%s</text>'
                   % (x0 - 6, y + 3.5, GREY, format(int(round(v)), ",d")))
    if xlabels:
        for xv, lab in xlabels:
            out.append('<text x="%.1f" y="%d" font-size="9.5" fill="%s" text-anchor="middle">%s</text>'
                       % (xv, y1 + 15, GREY, lab))
    out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#b8c8cc"/>' % (x0, y1, x1, y1))
    return "".join(out)


def line_chart(series, xmax, base, vmin, vmax, xlabel="ปี", unit="บาท", w=660, h=300):
    """Compounding curves from a shared principal.

    series: [(legend_label, annual_rate, color)]. base = amount at year 0 (e.g. 100000),
    vmin/vmax in the same units. Keep vmin above 0 so the gap between rates stays legible;
    labels go in a two-column legend because end-of-line labels collide once curves converge.
    """
    x0, y0, x1, y1 = 74, 68, w - 24, h - 40

    def yy(v):
        return y1 - (y1 - y0) * (v - vmin) / (vmax - vmin)

    body = [_grid(x0, y0, x1, y1, vmin, vmax, 4,
                  [(x0 + (x1 - x0) * i / 5, str(int(xmax * i / 5))) for i in range(6)])]
    body.append('<text x="%d" y="%d" font-size="9.5" fill="%s" text-anchor="end">%s</text>'
                % (x1, y1 + 30, GREY, xlabel))
    body.append('<text x="%d" y="%d" font-size="9.5" fill="%s" text-anchor="end">%s</text>'
                % (x0 - 6, y0 - 10, GREY, unit))
    for k, (label, rate, col) in enumerate(series):
        lx, ly = x0 + (k % 2) * 300, 16 + (k // 2) * 20
        body.append('<rect x="%d" y="%d" width="14" height="3.2" fill="%s" rx="1.5"/>'
                    % (lx, ly - 7, col))
        body.append('<text x="%d" y="%d" font-size="9.6" fill="%s">%s</text>'
                    % (lx + 20, ly, INK, label))
    for label, rate, col in series:
        pts = []
        for i in range(int(xmax) * 2 + 1):
            yr = i / 2.0
            pts.append((x0 + (x1 - x0) * yr / xmax, base * (1 + rate) ** yr))
        d = "M" + " L".join("%.1f,%.1f" % (x, yy(v)) for x, v in pts)
        body.append('<path d="%s" fill="none" stroke="%s" stroke-width="2.4"/>' % (d, col))
        body.append('<circle cx="%.1f" cy="%.1f" r="3" fill="%s"/>' % (pts[-1][0], yy(pts[-1][1]), col))
    return _svg("".join(body), w, h)


def column_chart(items, vmax, ref=None, ref_label="", w=660, h=300):
    """items: [(label_with_newlines, value, color)]; ref = dashed reference value (0-based axis)."""
    x0, y0, x1, y1 = 70, 26, w - 20, h - 52
    body = [_grid(x0, y0, x1, y1, 0, vmax, 4)]
    slot = (x1 - x0) / len(items)
    for i, (lab, v, col) in enumerate(items):
        cx = x0 + slot * (i + 0.5)
        bp = (y1 - y0) * v / vmax
        body.append('<rect x="%.1f" y="%.1f" width="92" height="%.1f" fill="%s" rx="2"/>'
                    % (cx - 46, y1 - bp, bp, col))
        body.append('<text x="%.1f" y="%.1f" font-size="12" fill="%s" font-weight="700" '
                    'text-anchor="middle">%s</text>' % (cx, y1 - bp - 8, col, format(int(v), ",d")))
        for j, line in enumerate(lab.split("\n")):
            body.append('<text x="%.1f" y="%.1f" font-size="9.8" fill="%s" text-anchor="middle">%s</text>'
                        % (cx, y1 + 16 + j * 13, INK, line))
    if ref is not None:
        bp = (y1 - y0) * ref / vmax
        body.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" stroke-width="1.6" '
                    'stroke-dasharray="5 4"/>' % (x0, y1 - bp, x1, y1 - bp, GOLD))
        body.append('<text x="%d" y="%.1f" font-size="9.5" fill="%s" text-anchor="end">%s</text>'
                    % (x1 - 4, y1 - bp - 6, GOLD, ref_label))
    return _svg("".join(body), w, h)


def hbar_chart(items, vmax, w=660, h=250, unit="%"):
    """items: [(label, value, color)] horizontal bars, value printed at the bar end."""
    x0, y1 = 132, h - 42
    body = []
    for i, (lab, v, col) in enumerate(items):
        y = 30 + i * 46
        wpx = (w - x0 - 90) * v / vmax
        body.append('<text x="%d" y="%d" font-size="10.5" fill="%s" text-anchor="end">%s</text>'
                    % (x0 - 10, y + 18, INK, lab))
        body.append('<rect x="%d" y="%d" width="%.1f" height="34" fill="%s" rx="2"/>'
                    % (x0, y, max(wpx, 2), col))
        body.append('<text x="%.1f" y="%d" font-size="11" fill="%s" font-weight="700">%.2f%s</text>'
                    % (x0 + wpx + 8, y + 22, col, v, unit))
    body.append('<line x1="%d" y1="%d" x2="%d" y2="24" stroke="#b8c8cc"/>' % (x0, h - 32, x0))
    return _svg("".join(body), w, h)


def render(template_path, out_pdf, charts):
    """charts: {"CHART_FEE": svg_string, ...} replacing {{CHART_FEE}} in the template."""
    from weasyprint import HTML
    tpl = pathlib.Path(template_path).read_text(encoding="utf-8")
    for key, svg in charts.items():
        tpl = tpl.replace("{{%s}}" % key, svg)
    assert "{{" not in tpl, "unreplaced chart placeholder left in template"
    pathlib.Path(out_pdf).parent.mkdir(parents=True, exist_ok=True)
    HTML(string=tpl, base_url=str(pathlib.Path(template_path).parent)).write_pdf(out_pdf)
    return out_pdf


def preview(pdf, outdir=".", dpi=100):
    """Render every page to PNG; feed these to vision_analyze before delivery."""
    import pymupdf
    doc = pymupdf.open(pdf)
    paths = []
    for i in range(doc.page_count):
        p = pathlib.Path(outdir, "p%d.png" % (i + 1))
        doc[i].get_pixmap(dpi=dpi).save(str(p))
        paths.append(str(p))
    return doc.page_count, paths


if __name__ == "__main__":
    # Example wiring — replace with the real report's data.
    charts = {
        "CHART_LINES": line_chart([("ไม่มีค่าธรรมเนียม — 265,330 บาท", 0.05, PAL[0]),
                                   ("ค่าธรรมเนียม 2.00% — 180,611 บาท", 0.03, PAL[3])],
                                  xmax=20, base=100000, vmin=90000, vmax=280000),
        "CHART_COLS": column_chart([("ฝากออมทรัพย์\n0.25% ต่อปี", 492150, PAL[3]),
                                    ("กองทุนดัชนี\n3.78% ต่อปี", 715690, PAL[0])],
                                   vmax=900000, ref=480000, ref_label="เงินต้น 480,000 บาท"),
        "CHART_BARS": hbar_chart([("10 ปี", 3.78, PAL[0]), ("เงินฝาก", 0.25, GOLD)], vmax=10),
    }
    render("template.html", "out.pdf", charts)
    print(preview("out.pdf"))
