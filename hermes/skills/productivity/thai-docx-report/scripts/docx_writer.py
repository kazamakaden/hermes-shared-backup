#!/usr/bin/env python3
"""Minimal OOXML .docx writer (no external deps) tuned for Thai reports.

Usage:
    import sys; sys.path.insert(0, '/tmp')
    from docx_writer import build, para, para_runs, h1, h2, bullet, table
    parts = [para('Title', bold=True, size=44, align='center'), h1('1. ...'), bullet('...')]
    # run-level styling (underline / per-span colour) in ONE paragraph:
    parts.append(para_runs([('นักศึกษาและครูผู้สอน', {'underline': True, 'color': '1D4ED8'}),
                            (': “อยากบอกว่าเครื่องในห้องไหนเสีย”', {})]))
    build(parts, '/root/report.docx')
"""
import zipfile, datetime, os, sys

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')

CONTENT_TYPES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
</Types>'''

RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
</Relationships>'''

DOC_RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>'''

STYLES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles ''' + NS + '''>
<w:docDefaults><w:rPrDefault><w:rPr>
<w:rFonts w:ascii="Sarabun" w:hAnsi="Sarabun" w:cs="Sarabun"/>
<w:sz w:val="28"/><w:szCs w:val="28"/><w:lang w:val="en-US" w:cs="th-TH"/>
</w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:line="320" w:lineRule="auto" w:after="120"/></w:pPr></w:pPrDefault>
</w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
</w:styles>'''

CORE = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
 xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/"
 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<dc:title>{title}</dc:title><dc:creator>Hermes Agent</dc:creator>
<cp:lastModifiedBy>Hermes Agent</cp:lastModifiedBy>
<dcterms:created xsi:type="dcterms:W3CDTF">{ts}</dcterms:created>
<dcterms:modified xsi:type="dcterms:W3CDTF">{ts}</dcterms:modified>
</cp:coreProperties>'''


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def rpr(bold=False, size=28, color=None, italic=False, underline=False, font=None):
    """Run properties in CT_RPr schema order: rFonts, b, bCs, i, color, sz, szCs, u.

    `u` MUST come after `sz`/`szCs` — a strict reader rejects the part otherwise
    even though most viewers still render it.
    """
    f = f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>' if font else ''
    s = f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    b = '<w:b/><w:bCs/>' if bold else ''
    i = '<w:i/>' if italic else ''
    c = f'<w:color w:val="{color}"/>' if color else ''
    u = '<w:u w:val="single"/>' if underline else ''
    return f'<w:rPr>{f}{b}{i}{c}{s}{u}</w:rPr>'


def run(text, **style):
    return f'<w:r>{rpr(**style)}<w:t xml:space="preserve">{esc(text)}</w:t></w:r>'


def para_runs(runs, align=None, indent=0, space_before=0, space_after=120,
              size=28, hanging=False):
    """One paragraph built from [(text, {bold,color,italic,underline}), ...].

    Each span becomes its own <w:r> so a Thai sentence keeps per-word underline /
    colour while still wrapping as a single paragraph.
    """
    ppr = ['<w:pPr>']
    ppr.append(f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="320" w:lineRule="auto"/>')
    if indent:
        ppr.append(f'<w:ind w:left="{indent}"' + (' w:hanging="240"' if hanging else '') + '/>')
    if align:
        ppr.append(f'<w:jc w:val="{align}"/>')
    ppr.append(f'<w:rPr><w:sz w:val="{size}"/><w:szCs w:val="{size}"/></w:rPr>')
    ppr.append('</w:pPr>')
    body = ''.join(run(t, size=size, **style) for t, style in runs)
    return f'<w:p>{"".join(ppr)}{body}</w:p>'


def para(text, **kw):
    """Single-style paragraph. Style keys and layout keys are split here so a caller
    can pass bold=color=... and align=size=... in one call."""
    style = {k: v for k, v in kw.items() if k in ('bold', 'color', 'italic', 'underline', 'font')}
    layout = {k: v for k, v in kw.items() if k in ('align', 'indent', 'space_before',
                                                   'space_after', 'size', 'hanging')}
    layout.pop('size', None)
    size = kw.get('size', 28)
    if not text:
        return para_runs([], size=size, **layout)
    return para_runs([(text, style)], size=size, **layout)


def h1(text):
    return para(text, bold=True, size=36, color='1F3864', space_before=280, space_after=140)


def h2(text):
    return para(text, bold=True, size=30, color='2E5496', space_before=200, space_after=100)


def bullet(text, level=0):
    ind = 360 + level * 360
    ppr = (f'<w:pPr><w:spacing w:after="80" w:line="320" w:lineRule="auto"/>'
           f'<w:ind w:left="{ind}" w:hanging="240"/>'
           f'<w:rPr><w:rFonts w:ascii="Sarabun" w:hAnsi="Sarabun" w:cs="Sarabun"/>'
           f'<w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:pPr>')
    mark = '\u2022' if level == 0 else '\u2013'
    return (f'<w:p>{ppr}<w:r>{rpr()}<w:t xml:space="preserve">{mark}  {esc(text)}</w:t></w:r></w:p>')


def cell(text, bold=False, width=3000, shade=None, size=24):
    shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{shade}"/>' if shade else ''
    return (f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>{shd}'
            f'<w:tcMar><w:top w:w="80" w:type="dxa"/><w:left w:w="100" w:type="dxa"/>'
            f'<w:bottom w:w="80" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tcMar>'
            f'</w:tcPr><w:p><w:pPr><w:spacing w:after="40" w:line="280" w:lineRule="auto"/></w:pPr>'
            f'<w:r>{rpr(bold=bold, size=size)}<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p></w:tc>')


def table(rows, widths, header_shade='D9E2F3'):
    border = ('<w:tblBorders>'
              '<w:top w:val="single" w:sz="8" w:color="8EAADB"/>'
              '<w:left w:val="single" w:sz="8" w:color="8EAADB"/>'
              '<w:bottom w:val="single" w:sz="8" w:color="8EAADB"/>'
              '<w:right w:val="single" w:sz="8" w:color="8EAADB"/>'
              '<w:insideH w:val="single" w:sz="6" w:color="8EAADB"/>'
              '<w:insideV w:val="single" w:sz="6" w:color="8EAADB"/>'
              '</w:tblBorders>')
    out = [f'<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/>{border}</w:tblPr><w:tblGrid>']
    for w in widths:
        out.append(f'<w:gridCol w:w="{w}"/>')
    out.append('</w:tblGrid>')
    for i, row in enumerate(rows):
        out.append('<w:tr>')
        if i == 0:
            out.append('<w:trPr><w:tblHeader/></w:trPr>')
        for j, c in enumerate(row):
            out.append(cell(c, bold=(i == 0), width=widths[j], shade=header_shade if i == 0 else None))
        out.append('</w:tr>')
    out.append('</w:tbl>')
    out.append(para('', space_after=60))
    return ''.join(out)


def build(body_parts, path, title='Report'):
    body = ''.join(body_parts)
    sect = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1418" '
            'w:header="709" w:footer="709" w:gutter="0"/></w:sectPr>')
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
           f'<w:document {NS}><w:body>{body}{sect}</w:body></w:document>')
    ts = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', CONTENT_TYPES)
        z.writestr('_rels/.rels', RELS)
        z.writestr('word/document.xml', doc)
        z.writestr('word/styles.xml', STYLES)
        z.writestr('word/_rels/document.xml.rels', DOC_RELS)
        z.writestr('docProps/core.xml', CORE.replace('{ts}', ts).replace('{title}', esc(title)))
    return path
