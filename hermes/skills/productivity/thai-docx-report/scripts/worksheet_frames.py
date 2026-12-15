#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Paste frames + ruled writing lines for Thai fill-in worksheets.

Companion to docx_writer.py (same directory). Usage:

    import sys
    sys.path.insert(0, '/root/.hermes/skills/productivity/thai-docx-report/scripts')
    from docx_writer import build, para, h1, h2, bullet, table
    from worksheet_frames import frame, line

    parts = [h2('7.1 ตรวจสอบความพร้อมของเครื่อง'), para('ภาพหน้าจอที่ต้องแปะ: ...'), frame(height=3200)]
    build(parts, '/root/out.docx')

Both helpers return a complete block (table/paragraph + trailing spacer paragraph),
so append them straight into the parts list; do not add your own spacer.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_writer import esc, rpr  # noqa: E402

GREY = '9CA3AF'
USABLE = 9350  # A4 usable width in twips for docx_writer's page margins
FRAME_HINT = '[ \u0e41\u0e1b\u0e30\u0e20\u0e32\u0e1e\u0e2b\u0e19\u0e49\u0e32\u0e08\u0e2d\u0e15\u0e23\u0e07\u0e19\u0e35\u0e49 \u2014 \u0e04\u0e25\u0e34\u0e01\u0e43\u0e19\u0e01\u0e23\u0e2d\u0e1a \u0e41\u0e25\u0e49\u0e27\u0e01\u0e14 Ctrl + V ]'


def frame(hint=FRAME_HINT, height=3000, width=USABLE, color=GREY):
    """Dashed 1x1 table = the box the learner pastes a screenshot into.

    w:hRule="atLeast" (not "exact") is the point: a pasted image grows the row
    instead of being clipped to the placeholder height.
    """
    b = ''.join(f'<w:{side} w:val="dashed" w:sz="8" w:color="{color}"/>'
                for side in ('top', 'left', 'bottom', 'right'))
    cell = (f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>'
            '<w:tcMar><w:top w:w="80" w:type="dxa"/><w:left w:w="100" w:type="dxa"/>'
            '<w:bottom w:w="80" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tcMar>'
            '<w:vAlign w:val="center"/></w:tcPr>'
            '<w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/>'
            '<w:jc w:val="center"/></w:pPr>'
            f'<w:r>{rpr(size=20, color=color)}<w:t xml:space="preserve">{esc(hint)}</w:t></w:r>'
            '</w:p></w:tc>')
    return ('<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:jc w:val="center"/>'
            f'<w:tblBorders>{b}</w:tblBorders></w:tblPr>'
            f'<w:tblGrid><w:gridCol w:w="{width}"/></w:tblGrid>'
            f'<w:tr><w:trPr><w:trHeight w:val="{height}" w:hRule="atLeast"/></w:trPr>{cell}</w:tr>'
            '</w:tbl>'
            + line('', space_after=60))


def line(text='', space_after=140, color=GREY, size=24):
    """One ruled (bottom-bordered) paragraph to write on by hand or in Word."""
    ppr = (f'<w:pPr><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="{color}"/></w:pBdr>'
           f'<w:spacing w:before="0" w:after="{space_after}" w:line="320" w:lineRule="auto"/></w:pPr>')
    run = f'<w:r>{rpr(size=size)}<w:t xml:space="preserve">{esc(text) if text else " "}</w:t></w:r>'
    return f'<w:p>{ppr}{run}</w:p>'
