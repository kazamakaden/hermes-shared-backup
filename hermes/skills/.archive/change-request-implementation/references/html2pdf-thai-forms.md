# html2pdf.js + Thai office forms (A4 quotation / purchase-request PDFs)

Applies when a React page renders a paper form to A4 with `html2pdf.js`
(html2canvas → jsPDF) and the client wants it printed, monochrome, or changed wording.

## Page geometry

- Lay the form out in pixels at 96 dpi: `794 x 1120 px` = A4. `jsPDF {unit:'mm', format:'a4', margin:0}`
  then maps 1:1, so what the browser shows is what prints.
- Keep row heights and column widths as named constants; the paper original (an .xlsx form) has a fixed
  row count per page (e.g. 20) and clients compare against it.
- **Reserve the printer's non-printable zone — `margin: 0` in jsPDF means "no PDF margin", not "safe to
  print".** A form whose table ends exactly at 794 px / 1120 px prints with the right and bottom table
  rules cut off, because every office printer has ~5–10 mm it cannot reach. The PNG and the on-screen
  preview look perfect, so the defect only appears on paper after the client prints.
  Use `const PAD = 38` (10 mm @96 dpi) and pad all four sides, then re-derive everything that was sized
  against the old content width:

  ```ts
  const PAD = 38;                      // 10 mm
  const PAD_X = PAD;
  const COL_WIDTHS = [55, 205, 62, 62, 100, 112, 122];   // sums to 794 - 2*38 = 718
  const ROW_HEIGHT = 29;               // 20 rows + header + totals must fit 1120 - 2*38
  padding: `${PAD}px ${PAD_X}px ${PAD}px`
  ```

  Mirror every inner width that hard-codes a column (`gridTemplateColumns: '100px 112px'`, a
  `width: 212` on the span header, `'330px 1fr'` on the policy rows) or the header stops lining up with
  the body. Measure instead of guessing: read `page.getBoundingClientRect().height` and `table.bottom`
  in the browser and require `table.bottom <= 1120 - PAD` before shipping.

## Grid rules that survive html2canvas

- **A fixed-px sub-grid inside a bordered parent is off by the border width.** A header cell spanning two
  columns (100 + 112 = 212) has only 210 px of content once its 1.5 px borders are subtracted, so the
  inner `gridTemplateColumns: '100px 112px'` overflows 2 px and paints one extra (or one short) rule.
  Drop the hard `width` on the parent and make the sub-grid `1fr 1fr` with `width: '100%'`.
- **Thai strings have no spaces, so a cell's min-content width is the whole phrase.** That widens the grid
  track and pushes the row past the table's right border, covering it — it reads as "the right column line
  is gone" only in the printed totals rows. Put `overflowWrap: 'anywhere'` on the cell style (`wordBreak:
  'break-word'` does NOT change min-content, so it does not fix this) and `overflow: 'hidden'` on the row.
- **When you narrow the content width, re-check every label column.** A policy list label that fitted at
  345 px wraps at 330 px and drops the trailing `ด้านที่` / `นโยบายที่` onto a second line. Widen the label
  track (400 px fits the 11-option row) and confirm all five lines are single-line in the render.

## Vertical centring in bars and cells

`display:flex; alignItems:center` is not honoured consistently by html2canvas: a bold 20 px title inside a
44 px bar lands ~10 px low and spills over the bottom border. Centre with the line box first
(`lineHeight ≈ height − borders`, `textAlign: 'center'`, `boxSizing: 'border-box'`), then compensate for the
font's ascent **only while capturing**:

```tsx
// page wrapper publishes the shift for the current font scale
style={{ ['--doc-shift' as string]: `${-12 * scale}px` }}
```
```css
/* applied only while capturing */
[data-pdf-capture='1'] .doc-title-text,
[data-pdf-capture='1'] .doc-baht-text { margin-top: var(--doc-shift, -10px); }
```
```ts
el.dataset.pdfCapture = '1';
await new Promise((r) => requestAnimationFrame(() => r(null)));   // let the DOM re-lay out
/* … html2pdf … */
delete el.dataset.pdfCapture;                                      // also in catch/finally
```

**Never leave that shift inline in the component.** The browser already centres the glyphs, so an inline
`marginTop` fixes the PDF and makes the live preview look off-centre — the client reports the title again
and you chase a layout bug that only exists on screen. One calibration per font option is enough: shift
scales with the font's `scale`, so derive the multiplier from a single 300 dpi measurement.

Then verify numerically, not by eye: at 300 dpi the title's ink rows must centre on the bar's centre
(38..82 → 60) within ±2 px, and its ink columns on the page centre (397) within ±1 px. The horizontal
usually needs nothing; the vertical is where the glyphs drift. Measure BOTH surfaces — DOM span centre via
`getBoundingClientRect` against the bar centre, and the PDF ink centre at 300 dpi against the same value —
because "centred in the PDF" and "centred on screen" are two different bugs with the same complaint.

## Multi-page forms (>2 pages) and the on-screen preview

- Each page is an independent `794×1120` div with `pageBreakBefore: 'always'`; html2pdf slices them 1:1, so
  `ceil(items / rowsPerPage)` pages is the correct expectation. Prove it with a matrix, not one sample:
  45 items → 3 pages, 61 → 4, 100 → 5, every page carrying ink and only the last carrying the totals block.
- **Test at three pages and beyond, not one and two.** The totals block (≈130 px) exists only on the last
  page, so a last page with one or two rows is the tightest layout in the document — that is where the
  baht-text row or the closing double rule overflows. Give the text row an explicit `height: 40` and
  `overflow: 'visible'` on the cell that holds the words: a 34 px row plus `overflow: hidden` clips the
  shifted glyphs outside the frame and the words print below the table.
- **A tall preview reads as a broken document, and scrolling is not the answer.** With N pages the preview
  is N×1120 px and the client sees page 2 cut mid-table; a scroll container with `‹ n / N ›` fixes the
  reading, but the expected behaviour is a **page viewer**: the arrow REPLACES the visible page and a
  numeric input jumps to a typed page (`หน้า [2] / 4`, Enter to go). Render exactly one page on screen:

  ```tsx
  // QuotationPreview: pageToShow is 0-based, showAllPages forces the full document
  const visibleIndexes =
    showAllPages || pageToShow === undefined ? pages.map((_, i) => i) : [pageToShow];
  ```

  and pass `showAllPages={isGenerating}` so the export path still sees every page; a pager that hides
  pages in the DOM silently turns a 4-page PDF into a 1-page PDF.
- **Verify the pager by DOM state, not by scroll offset**: drive it over CDP, click next/prev by
  `aria-label`, and assert the input value AND `document.querySelectorAll('.doc-page').length === 1`
  (typing `2` + Enter must land on page 2, arrows must clamp at 1 and N). Then download once and confirm
  the PDF still has `ceil(items/rowsPerPage)` pages — that is the regression the pager introduces.

## When the raster still drifts: hand paper output to the browser print engine

The capture-only shift above calibrates ONE line in a bar. It does **not** rescue `display:flex`
`alignItems:center` table cells: text there sits ~9.5 px low at a 15.6 px font, and every attempt to
compensate inside the cell fails in html2canvas rather than fixing it —
`margin-top` on a block span inside the flex cell makes the text vanish from the canvas entirely,
`position: relative; top` with a negative offset does the same, and a capture-only `padding-bottom`
collapses the header row and shifts the whole table. Do not iterate on those.

**The client names one label; the defect is in every cell.** Before touching CSS, measure the whole table:
render at 300 dpi, take the rows where >300 sample pixels along the table width are dark as the horizontal
rules, then for each band report `gap_top` / `gap_bottom` of the ink in each column. A drift reads as
`gap_top 18 / gap_bottom 1` in *every* band — if that is what you see, no amount of per-cell tuning helps
and the answer is the print engine below. If only one band is off, it is a real layout bug (a fixed-px
sub-grid or a wrapped label), not the raster engine.

Instead ship a **print** button that lets the browser render the paper:

```css
@media print {
  @page { size: A4; margin: 0; }
  html, body, #root, #root > div, main { height: auto !important; min-height: 0 !important; margin: 0 !important; padding: 0 !important; background: #fff !important; }
  /* collapse the app shell with display:none — visibility:hidden leaves the layout height and prints blank pages */
  header, footer, .doc-print-head, .doc-print-side, main > :not(.doc-print-shell) { display: none !important; }
  .doc-print-shell, .doc-print-grid, .doc-print-col { display: block !important; padding: 0 !important; margin: 0 !important; max-width: none !important; gap: 0 !important; }
  .doc-print-area .doc-page { height: 1118px !important; min-height: 1118px !important; }
}
```

- `height: 1118px` on the printed page divs is what kills the blank trailing page: 1120 px = 296.3 mm and
  Chrome rounds the document up past one 297 mm sheet. The same 2 px trick applies to the exported PDF.
- The button must render ALL pages before printing (`setIsPrinting(true)` → two `requestAnimationFrame`
  waits → `window.print()`), because the on-screen viewer holds one page. A print state that is
  not wired into the preview's show-all prop prints page 1 only and looks like data loss.
- **Reset that state on `afterprint`, never right after `window.print()`.** In a headless / automated
  run `window.print()` returns immediately, so a `finally { setIsPrinting(false) }` collapses the DOM
  back to one page before anything captures it — the printed document then has a single sheet and the
  bug hides in production (`await`ing the call does not help; the dialog is what holds the DOM).
  Attach `window.addEventListener('afterprint', finish, { once: true })` plus a `setTimeout(finish,
  60_000)` guard so a browser that never fires the event does not leave every page mounted.
- Verify without opening a dialog: `Emulation.setEmulatedMedia({media:'print'})`, then
  `Page.printToPDF({ printBackground: true, preferCSSPageSize: true })`. Assert the page box is
  209.9 × 297.0 mm, the app header is `visibility: hidden`, and each page carries ink. This is the same
  engine the user's Ctrl+P uses, so it is a real test, not a proxy.
- Give the client one sentence on Scale: print at 100%, never "Fit to printable area" — the fit mode
  rescales the sheet and re-introduces the clipped right rule.

## Blank trailing page

`html2pdf().save()` appends an empty page whenever the element height lands exactly on the A4 edge.
Deleting the page after the fact is safe **only when that page is actually blank**:

```ts
const expected = Math.max(1, Math.ceil(items.length / ROWS_PER_PAGE));
const pdf = (await html2pdf().set(options).from(el).toPdf().get('pdf')) as {
  internal: { getNumberOfPages: () => number };
  deletePage: (n: number) => void;
  save: (name: string) => void;
};
while (pdf.internal.getNumberOfPages() > expected) pdf.deletePage(pdf.internal.getNumberOfPages());
pdf.save(fileName);
```

If the page you deleted carried rows or the closing rule, `deletePage` merely hides the overflow and the
bottom of the form prints cut. Confirm the page was blank (`verify-mono-pdf.py` reports `dark=0` for it)
and otherwise fix the vertical rhythm — title bar 52→46, policy row 30→24, summary rows 34/32/30→32/30/28,
rows 30→29 — so the content really fits inside `1120 - 2*PAD`.

Type the returned object yourself (jsPDF has no bundled types through html2pdf) and keep the filename
in a `const fileName`, otherwise `options.filename` is `string | undefined` and `strict` TS rejects
`pdf.save(options.filename)`.

## Thai fonts

Await fonts before capture or html2canvas silently falls back and Thai glyphs reflow/overflow:

```ts
await Promise.all([
  document.fonts.load(`13px ${family}`),
  document.fonts.load(`bold 13px ${family}`),
  document.fonts.load(`bold 20px ${family}`),
]);
await document.fonts.ready;
await new Promise((r) => requestAnimationFrame(() => r(null)));
```

## Monochrome brief ("black text on white paper")

- Define `const PAPER = '#FFFFFF'` and `const INK = '#000000'` and use only those; remove every
  `NAVY`/`HEADER_BLUE`/`TOTAL_BG` token so colour cannot reappear in a nested cell.
- Convert a filled header bar to white fill + black border + black bold text. **Do not invert** to a
  black bar with white glyphs unless the client's own sample form shows it — Thai office forms mean
  black glyphs, white paper, nothing else.
- Header/table cells that relied on a fill for contrast need `fontWeight: 700` + borders to stay legible.
- A closing rule belongs on the last row's `borderBottom` (`3px double #000`), not on a separate
  zero-height div: the div's line sits on the text baseline of the row above and crosses the
  สระ/วรรณยุกต์ (ascenders) of the last total row.

## Total in words (Thai)

Reuse the project's existing baht-text helper (search `bahttext`, `bahtText`, `formatThaiBath`); do not
write a second one. Clients here expect the label and the words in **one cell with no rule between them
("it can be together with รวมทั้งสิ้น (ตัวอักษร)")**, on the row that also carries the closing double rule:

```tsx
<div style={{...rowStyle, height: 40, minHeight: 40, borderBottom: `3px double ${INK}`}}>
  <div style={{...total, gridColumn: '1 / span 7', justifyContent: 'flex-start', gap: 8,
               lineHeight: '34px', overflow: 'visible', ...lastCell}}>
    <span className="doc-baht-text">
      รวมทั้งสิ้น (ตัวอักษร) {bahtText(totals.grandTotal)}
    </span>
  </div>
</div>
```

The row needs the extra height and `overflow: 'visible'` on the cell: at 34 px with `overflow: 'hidden'`
the ascent-shifted glyphs are clipped and the words print outside/below the table frame on the last page.

Do not split it into label-cell + amount-cell across two grid spans: the client reads the divider as a
missing/misplaced line and asks for the split to be removed.

The helper must yield `…บาทถ้วน` for whole amounts and `…บาท…สตางค์` otherwise; spot-check one value in
the rendered PDF rather than trusting the unit test names.

## Removing a document number (or date) from the form only

Delete the display row and the "waiting for the number" download guard together, and compute the date
locally (`thaiDateLabel(bangkokTodayIso())`) so the download cannot hang on a failed API call. Leave the
allocator / serverless function / counter / database alone unless the client says to delete them.

A follow-up "วันที่เอาออก" ("take the date out") after the number has already been removed is the same
scoped edit: drop the date cell, keep the requester/department line, keep the underlying numbering
subsystem, and say in the report which header fields remain.
