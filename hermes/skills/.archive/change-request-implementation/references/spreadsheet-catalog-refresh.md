# Refreshing a catalog / dataset from a client spreadsheet

Applies when the client's change list ends with "clear the catalog and load this new data" and the
data arrives as `.xlsx` attachments to the chat.

## Identify which file is actually new

Clients often attach two workbooks: the vendor quote they want used **and** the workbook the current
data was built from. Before deleting anything:

1. Read every sheet of every file (`openpyxl.load_workbook(path, data_only=True)`; `pip install openpyxl`
   when the repo has no xlsx dependency) and count item rows.
2. Compare each file against the repo's generated data file: its header usually names the source
   (`// AUTO-GENERATED from "<file>.xlsx"`) and the row count matches one of the attachments exactly.
   A file whose row count and sample (name, price) pairs already match the live catalog is the *old*
   source, not the new one.
3. Say the comparison out loud in the report ("file B = 252 rows = current source, file A = 41 rows =
   new") and offer the merge variant in one line. Do not silently pick when counts disagree.

## Parse like a messy paper form

- Skip preamble rows: the real header (`ลำดับ` / `No.`) sits under company name, `ใบเสนอราคา…`,
  `ข้าพเจ้า`, taxpayer-id lines. Find the header row, then read rows below it.
- An item row = numeric first column + non-empty description. Blank rows and totals rows are dropped;
  collect them in an `anomalies` list and print its length instead of failing.
- Column maps vary per vendor: one file has `ลำดับ|รายการ|ขนาด|รุ่น|ยี่ห้อ|หน่วยนับ|ราคา|หมายเหตุ`, another
  `No.|รหัส/รายละเอียด|จำนวน|หน่วย|หน่วยละ|ราคารวมภาษี`. Map by header text, not position.
- Prices: `parseFloat(String(v).replace(/,/g,''))`; a blank price becomes `0` with note `สอบถาม`, never
  `NaN`. Report the `price=0` count.

## Regenerate, never hand-edit the data file

- Write a `scripts/gen-products-<source>.mjs` that reads a JSON extract and rewrites the data module,
  mirroring the repo's existing generator output byte-for-byte: same `// AUTO-GENERATED` header comment,
  same `export const products: Product[]` line shape, and the `export const categories: string[]`
  list — other code imports `categories`, so dropping it breaks the app silently.
- Keep the extracted JSON next to the generator (small, diffable) so the next refresh is one command;
  if the repo already gitignores its raw extract, gitignore the new one too rather than committing a
  stray dump, and mention where the source lives.
- Assign categories with an ordered keyword `RULES` table (most specific first, fallback `อื่น ๆ`) instead
  of tagging rows by hand. Extend the table with the domain words that actually appear in the new sheet
  (paper weights/sizes, `โพสต์อิท`, `ขี้ผึ้ง`, `ลบคำผิด`); a missing keyword silently dumps items into `อื่น ๆ`.
- Ids are positional (`p001`, `p002`, …). Replacing the whole catalog renumbers ids, so anything keyed
  by product id (uploaded images, saved baskets in `localStorage`) shifts — say so in the report.

## Prove the swap

- `node scripts/gen-products-vendor.mjs` → expect `products: N`, `price=0: 0`, `anomalies: 0`.
- Typecheck + build with the exit status read (see SKILL.md step 5), then load the page and grep the
  rendered text for the live count (`สินค้าทั้งหมด N รายการ`) — the number in the UI is the assertion, not
  the row count in your extract.
- Check which store the running app reads: if the data module is only a seed (the API seeds it when the
  collection is empty), the deployed catalog keeps the old rows until they are replaced. Verify with a
  headless screenshot of the production page and read `สินค้าทั้งหมด N รายการ` from `document.body.innerText`;
  a rebuilt bundle plus a new `<meta>` is NOT evidence the dataset changed.
- Ship the replacement control when the API is admin-gated: the admin banner that writes the seed
  (`source === 'seed'`) already calls the replace endpoint — widen it to always render for admins with a
  "replace all" label, then hand the client one click (or ask for the DB URI and update the collection
  directly). Say plainly which of the two is still pending; do not call the swap finished.
- After the client reports they clicked the replacement, confirm it from outside rather than trusting the message:
  `curl -sS -o /tmp/api.json <site>/api/products`, then count the rows and print the first few names with a short
  `python3 -c` over that file. The public read endpoint is the ground truth for what the app renders; "data is in,
  old ones gone" is a claim, the row count is evidence, and the rendered count in the page is the second check.
- Re-run the document verifier afterwards: a catalog swap changes prices, so a sample PDF must still
  build with the new numbers.
