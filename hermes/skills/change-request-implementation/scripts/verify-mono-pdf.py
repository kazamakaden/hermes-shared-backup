#!/usr/bin/env python3
"""Prove a generated PDF is monochrome, complete, and inside the printable area.

Usage:
    python3 verify-mono-pdf.py out.pdf [more.pdf ...] [--expect-pages N] [--dpi 150]
                                   [--min-margin-mm 5] [--allow-bleed]

For every PDF it prints one line per page and writes `<name>-p<N>.png` beside the PDF:
    p1 colored=0 dark=5932 bottom_mm=13.6 right_mm=10.0 -> out-p1.png

Why the right margin matters as much as the bottom one: an element laid out flush to the
A4 edge (794x1120 px, jsPDF margin 0) passes every colour check and still prints with the
table's right and bottom rules cut off, because office printers have a non-printable band
of roughly 5-10 mm. Catch it here, not after the client prints.

Requires: pip install pypdfium2 pillow
Exit code 1 on any coloured pixel, wrong page count, a blank first page, or a content
margin smaller than --min-margin-mm (skip that last check with --allow-bleed).
"""
import os
import sys

import pypdfium2 as pdfium


COLOR_TOLERANCE = 8   # max channel spread still counted as greyscale
DARK_SUM = 300        # r+g+b below this counts as ink


def analyse(path: str, dpi: int) -> tuple[int, list[dict]]:
    doc = pdfium.PdfDocument(path)
    rows = []
    for index in range(len(doc)):
        img = doc[index].render(scale=dpi / 72).to_pil().convert("RGB")
        png = f"{os.path.splitext(path)[0]}-p{index + 1}.png"
        img.save(png)
        px = img.load()
        width, height = img.size
        colored = 0
        dark = 0
        last_y = 0
        last_x = 0
        for y in range(0, height, 3):
            for x in range(0, width, 3):
                r, g, b = px[x, y]
                if max(r, g, b) - min(r, g, b) > COLOR_TOLERANCE:
                    colored += 1
                if r + g + b < DARK_SUM:
                    dark += 1
                    last_y = max(last_y, y)
                    last_x = max(last_x, x)
        rows.append(
            {
                "colored": colored,
                "dark": dark,
                "bottom_mm": round((height - last_y) / dpi * 25.4, 1) if last_y else 0.0,
                "right_mm": round((width - last_x) / dpi * 25.4, 1) if last_x else 0.0,
                "png": png,
            }
        )
    return len(doc), rows


def main() -> int:
    args = sys.argv[1:]
    expect = None
    dpi = 150
    min_margin = 5.0
    allow_bleed = "--allow-bleed" in args
    if allow_bleed:
        args.remove("--allow-bleed")
    for flag in ("--expect-pages", "--dpi", "--min-margin-mm"):
        if flag in args:
            i = args.index(flag)
            value = int(float(args[i + 1]))
            del args[i:i + 2]
            if flag == "--expect-pages":
                expect = value
            elif flag == "--dpi":
                dpi = value
            else:
                min_margin = float(value)
    if not args:
        print(__doc__)
        return 2

    failed = False
    for path in args:
        pages, rows = analyse(path, dpi)
        print(f"{path} pages={pages}")
        for n, row in enumerate(rows, start=1):
            print(
                f"  p{n} colored={row['colored']} dark={row['dark']} "
                f"bottom_mm={row['bottom_mm']} right_mm={row['right_mm']} -> {row['png']}"
            )
            if row["colored"]:
                print(f"  FAIL p{n}: {row['colored']} non-greyscale samples")
                failed = True
            if row["dark"] == 0 and n == 1:
                print(f"  FAIL p{n}: no dark content (blank or wrongly deleted page)")
                failed = True
            if row["dark"] and not allow_bleed:
                for edge in ("bottom_mm", "right_mm"):
                    if row[edge] < min_margin:
                        print(
                            f"  FAIL p{n}: {edge}={row[edge]} < {min_margin} mm — '"
                            "content sits in the printer's non-printable band; "
                            "add page padding and re-derive column widths "
                            "(use --allow-bleed only for deliberate full-bleed designs)"
                        )
                        failed = True
        if expect is not None and pages != expect:
            print(f"  FAIL: expected {expect} pages, got {pages}")
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
