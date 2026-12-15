---
name: udtc-quotation-site
description: "Work on Kamin's UDTC quotation/PDF site (Project-pdf)."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [project, netlify, react, pdf, thai, mongodb]
    category: software-development
---

# UDTC office-supplies quotation site (Project-pdf)

## When to Use

Any request about the school supplies catalogue / quotation form for วิทยาลัยเทคนิคอุดรธานี:
"ฟอร์ม PDF", "แคตตาล็อก", "ใบขออนุมัติสั่งซื้อ", the GitHub repo `kazamakaden/Project-pdf`,
or the live site https://project-pdf-1.onrender.com/ (Render Web Service, live since 2026-11-16;
the old https://udontechnicalcollege.netlify.app/ is frozen on an earlier commit).
Confirm which build is served by fetching `/` and checking the `assets/index-*.js` hash before judging a fix.

## Where things live

- Repo (owner): `kazamakaden/Project-pdf`, branch `main`. Live site builds from **that** repo.
  The fork `69319010015/Project-pdf` is a scratch copy — **pushing the fork never deploys**;
  verify a deploy by checking that the served asset hash under `/assets/index-*.js` changed and
  contains a string you just added.
- When the served asset never changes, Netlify's **public** API says whether pours builds are queued or
  failing, without any token: `curl -s https://api.netlify.com/api/v1/sites/udontechnicalcollege.netlify.app`
  → `published_deploy.state` + `.commit_ref`; `curl -s "https://api.netlify.com/api/v1/sites/<site_id>/deploys?per_page=6"`
  → per-commit `state` (`ready` / `error`) and `commit_ref`. Treat a run of `error` states as a CI-side
  problem: prove the code locally with `npm ci && npm run build`, then ask the owner for the deploy log
  or `Trigger deploy` — build logs are NOT public (`/deploys/<id>/log` answers 404), so do not loop on
  re-rendering the local `dist/` and calling it the live result.
- GitHub identity available to the agent: `69319010015` (has **write** on the owner repo since
  2026-11-16, accepted via `gh api -X PATCH user/repository_invitations/<id>`).
- **Commit locally, then verify the push.** Work happens in `/root/build/Project-pdf`; a `git commit` there
  is not a shipped change. The sandbox usually starts without working GitHub credentials (`gh` missing,
  `GITHUB_TOKEN` empty, credential helper pointing at `/usr/bin/gh`) — fix that instead of handing the push
  back: install the CLI from the release tarball
  (`curl -sL -o gh.tgz https://github.com/cli/cli/releases/download/v<ver>/gh_<ver>_linux_amd64.tar.gz`,
  untar, `install -m 755 gh_<ver>_linux_amd64/bin/gh /usr/local/bin/gh`), then run
  `gh auth login --hostname github.com --git-protocol https --web --skip-ssh-key` **as a background pty**,
  read the one-time code it prints (`First copy your one-time code: XXXX-XXXX`), give Kamin that code plus
  https://github.com/login/device, and once he answers "ok" run `gh auth setup-git`. The code expires, so
  ask and wait in the same breath. Push with an explicit refspec — `git push origin HEAD:main` — because a
  stale local `origin/main` makes a plain `git push` look rejected even when it would fast-forward. Verify
  from outside: `curl -s "https://api.github.com/repos/kazamakaden/Project-pdf/commits?per_page=1"` shows the
  new sha, and `raw.githubusercontent.com/kazamakaden/Project-pdf/main/<file>` no longer holds the removed string.
- Catalogue rows live in **MongoDB**, served by `netlify/functions/products.ts`. `src/data/products.ts`
  is only a seed/fallback: merging a new `products.ts` changes nothing until the DB is replaced
  (admin panel → yellow bar → `แทนที่ทั้งชุด`, `POST /api/products {mode:'replace'}`, needs a Google
  admin token you cannot mint). `GET /api/products` seeds only when the collection is empty.
- Document layout lives in `src/components/quotation/QuotationPreview.tsx`; export in `QuotationPDF.tsx`.
- Verifiers: `scripts/verify-pdf.mjs` (browser → download PDF; env `ITEMS`, `MANY`, `SHOT`),
  `scripts/check-pager.mjs` (page arrows/input), `scripts/measure-page.mjs` (DOM heights/centering),
  `scripts/check-catalog.mjs` (counts `<img>`, `input[type=number]`, `<article>` cards, prints the `<h1>`, the
  first `กรรไกร` card's title + `<select>` options, and greps the page text for retired words such as
  `ภาษี`/`แคตตาล็อก` — the fastest proof that a wording/asset removal or a grouping change shipped; run it
  against the deployed URL too, and re-run once if it reports `cards: 0`, since the product fetch can still be
  in flight),
  `scripts/shot-quotation.mjs` (seeds `lmc-basket` in `localStorage`, clicks ตะกร้า → สร้างใบรายการ, then
  prints `getComputedStyle` borders per cell plus a screenshot),
  `scripts/gen-products-vendor.mjs` (regenerate `src/data/products.ts` from a vendor quote JSON),
  `scripts/env-to-render.mjs` (turn a `.env` into the block Render accepts).

## Build & test on this host

- Build in `/root/build/Project-pdf`, never `/tmp` (tmpfs is `noexec`): native `tsc` fails `EACCES`.
- Chromium for headless checks: the `/opt/playwright/...` tree does not survive a sandbox reset — when the
  pinned binary is missing, `apt-get update && apt-get install -y chromium` (Playwright's CDN URLs for old
  builds 404), then make the shim point at it: `#!/bin/sh` + `exec /usr/bin/chromium --no-sandbox
  --disable-dev-shm-usage --disable-gpu "$@"`, passed as `CHROME_PATH`. Confirm with `chromium --version`
  before blaming the page.
- `npm run build` = `tsc --noEmit && vite build && npm run build:api` — it must emit BOTH `dist/` and the
  `server/api/*.cjs` bundles. A hosting build command narrowed to `vite build` (or the old build) leaves the
  Render start command dying with `Cannot find module './api/products.cjs'`.
- A deployed site that never updates is a hosting-side state before it is a code problem (billing pause,
  wrong service type, queued build). Prove `npm ci && npm run build` locally, then read the host's own
  deploy state — see `references/deploy.md`.
- The in-app banner "แสดงข้อมูลสำรองที่ฝังมากับเว็บ …" means the browser could not reach MongoDB. Three
  messages cover almost every case and each has exactly one fix:
  - `SSL alert number 80` / `tlsv1 alert internal error` on :27017 → Atlas **Network Access** is missing the
    caller's IP (Render egress is dynamic on free plans, so it needs `0.0.0.0/0`). Reproduce in one call with
    the repo's own driver: `new MongoClient(uri,{serverSelectionTimeoutMS:12000})` → `connect()` → `ping`,
    run with `node` from inside the repo (not `/tmp`, the `mongodb` import resolves against `node_modules`).
  - `Invalid namespace specified: /udtc.products` → the db name carries a stray slash: `MONGODB_DB=/udtc` or
    a URI with no db path. Use `MONGODB_URI=…@host/udtc?retryWrites=true&w=majority` + `MONGODB_DB=udtc`.
  - the banner naming a **404**, or every path answering 404 including `/index.html` → the host is not
    running this server at all. Read the header: `x-render-routing: no-server` proves the Render service is
    a Static Site or never booted. Rebuild it as a **Web Service** (Build `npm ci && npm run build:render`,
    Start `node server/index.mjs`); a Static Site cannot be converted in place.
  After a DB fix, one `GET /api/products` seeds the 41-row catalogue automatically (marker
  `meta.catalog-seed-v1`), so an empty database fills itself on first fetch — do not hand-load rows.

## What the form must show (standing owner decisions)

- **No VAT anywhere in the quotation.** Kamin removed `ภาษีมูลค่าเพิ่ม 7%`: the summary is only
  `รวมค่าวัสดุ` → `รวมทั้งสิ้น` → `รวมทั้งสิ้น (ตัวอักษร)`, and `grandTotal === subtotal`. To keep it out:
  pass `computeTotals(items, false)` at **every** call site (`QuotationPDF`, `QuotationPreview`,
  `BasketPage`, `BasketDrawer`) and set `includeVat: false` in `src/store/basket.ts` — the store is
  persisted, so a returning browser can still carry `true`, which is exactly why the call sites must pass
  `false` rather than read the flag; and the basket's VAT switch/row plus the form's VAT help text go with it.
  Removing a visible label is not enough: a leftover help sentence kept the word “ภาษี” in the bundle.
- Prove a string is gone from the shipped bundle with `grep -o "<label>" dist/assets/*.js | wc -l`. The
  minified bundle is a **single line**, so `grep -c` answers `1` even when one occurrence remains and makes a
  half-finished removal look done.
- **Products are text-only — no images.** The owner removed every product picture (customers do not want
  them): `ProductCard` renders category/name/unit/price and deliberately has no `<img>`; the only images left
  on the site are the header/footer logo, which is why a correct check is "`<img>` count unchanged and not in
  the card markup", not "zero images".
- **The word is `รายการ`, not `แคตตาล็อก`, everywhere the user can read it** — nav label in `Header.tsx`, the
  catalogue page `<h1>` (`รายการวัสดุสำนักงาน`), basket empty states, and the admin/login "กลับ…" links.
  Removing the word from one component is not enough; check the rendered page text (see `check-catalog.mjs`).
- **Quantity is typed per row before adding.** Each card keeps a local `qty` state (default 1) and calls
  `addItem(product, quantity)`; the store already takes a quantity argument. Do not reintroduce add-one-at-a-time
  buttons — the owner asked for typing the amount instead of clicking N times.
- **Readable item text is a display concern, not a data concern.** Imported names arrive glued together
  (`กรรไกร8นิ้ว3M/1408`): `src/utils/text.ts` → `prettyThaiText()` inserts spaces at Thai↔digit/letter
  boundaries and around `/`, and is applied in `ProductCard` and in the PDF name cell. Cards render
  `ขนาด / รุ่น / ยี่ห้อ / หน่วย` as separate labelled lines instead of one run-on meta string. Never
  mass-rewrite `product.name` in MongoDB to fix spacing — one helper keeps the screen and the print in step.
- **Same-name variants share one card with a size selector.** The owner does not want `กรรไกร 6 นิ้ว`,
  `7 นิ้ว`, `8 นิ้ว` as three separate cards, and does not want the size embedded in the title. Group in
  `ProductCatalog` (a `useMemo` over the filtered list) on `baseNameOf(name, size).toLowerCase() + '|' + unit`,
  and pass `variants: Product[]` to `ProductCard`; the card keeps `selectedId` + `qty` state, shows the base
  name as the title, renders a `<select>` only when `variants.length > 1`, and prices/qty come from the
  selected variant. Group at render time only — the DB row count is unchanged (293 rows render as ~180 cards).
- **`baseNameOf()` must strip in a loop, not in one regex pass.** A single trailing-token strip leaves
  `กรรไกร 8 นิ้ว 3M / 1408` intact because the model code sits after the size phrase. Repeat until the string
  stops changing: drop a trailing size phrase (`<number> + นิ้ว/ซม/มม/เมตร/ลิตร/กก/กรัม/ออนซ์/หลา/ฟุต/แผ่น/ชุด`),
  else drop one trailing token **only if it contains a digit** (or is pure punctuation). Requiring a digit is
  what stops it eating words like `No.` or a brand tail; bail out on `parts.length <= 1` so a two-word name is
  never reduced to nothing, and fall back to the full pretty name when the result is empty. When a variant has
  no `size` field, derive its option label by removing `baseName` from the pretty name rather than printing
  the whole product name again.

## Catalogue data: importing a vendor price list (add-only)

- Parse with `openpyxl` (`pip install openpyxl` in the sandbox), sheet by sheet: locate the header row by the
  literal cell `รายการ`, then read by fixed positions (0=ลำดับ, 1=รายการ, 2=ขนาด, 3=รุ่น, 4=ยี่ห้อ,
  5=หน่วยนับ, 6=ราคา, 7=หมายเหตุ). Shifted columns are common — when the price cell is not numeric, scan the
  rest of the row for the first positive number before falling back to `0`, which the UI shows as
  "สอบถามราคา".
- Insert with `scripts/import-add.mjs` (`--dry` first): it keeps every existing row, skips duplicates on
  `name|size|model|brand|unit`, continues `seq` from the current max, and mints ids `x<seq>`. The sheet has
  no category column, so categories are bucketed by keywords in the name (กระดาษและสมุด, กาวและเทป,
  หมึกและงานพิมพ์, แฟ้มและจัดเก็บ, เครื่องเขียน, else อุปกรณ์สำนักงาน).
- **"Add, do not replace" is the owner's standing rule for a new price list.** Never touch the admin
  replace path (`POST /api/products {mode:'replace'}`) and never wipe the collection; prove the merge with
  `GET /api/products` count before and after, and spot-check the last inserted row.
- Commit the parsed rows next to the script (e.g. `catalog-<list>-add.json`) so a re-run never needs the
  spreadsheet again.

## Thai form printing — the rule that matters

- **html2canvas draws Thai text roughly 9.5 px lower than the browser does inside every table cell**
  (`align-items:center` or `line-height` both drift). Cell padding compensations either did nothing or
  made html2canvas drop the text entirely — do not re-attempt margin/`position:relative` hacks on spans.
- **Paper output goes through the browser print engine**, not html2pdf: the button is
  "พิมพ์ / บันทึก PDF" and calls `window.print()`. Ship a print stylesheet (`@media print`,
  `@page { size:A4; margin:0 }`, hide app chrome except `.doc-print-area`), render ALL pages before
  `window.print()`, and reset the all-pages state on `afterprint` (plus a ~60 s safety timeout) — reset
  any earlier and the DOM collapses to one page before the dialog captures it. Verified: 61 items →
  4 A4 pages (209.9 × 297.0 mm), text 7 px above / 11 px below centre instead of 18/1.
- The on-screen preview is a **pager, not a scroll**: render only the selected page (`pageToShow`) and
  switch to rendering every page only while printing/capturing (`showAllPages`). Hiding pages with CSS
  instead would hide them from the capture too and silently truncate the PDF to the page on screen.
- Keep 10 mm (38 px) margins inside the 794×1120 px page; zero margin is why printers drop the right
  and bottom rules. Also `overflowWrap:'anywhere'` + `overflow:hidden` on rows, or long Thai strings
  widen grid tracks and paint over the right border.
- `html2pdf.js` (the old raster export) is retired — it drifts Thai text and adds a blank page near A4.
- **Header labels in a fixed-height band: centre with `line-height`, never flex.** The two-row header
  (`ราคา/หน่วย` | `รวมเงิน` under `ราคาที่สืบทราบ/ประมาณการครั้งสุดท้าย`) renders high whenever the label cell
  relies on `display:flex; align-items:center` or on asymmetric padding such as `paddingBottom:18` inside a
  34 px row. Give each label `display:block; textAlign:center; lineHeight:'32px'; height:34; padding:0` and
  the line box centres in the band. Do not stack `minHeight` + flex + `marginTop:'auto'` on the row to fix
  it — those three fight each other and the pixels do not move.
- **Prove a layout fix against the deployed DOM, not a screenshot.** Measure `getBoundingClientRect()` for
  the label and its parent: `deltaCenter` must be `0` and the parent height the band you intended. Reach the
  quotation page without the PDF step by seeding the persisted basket
  (`localStorage['lmc-basket'] = {state:{items:[{product,quantity:1}],includeVat:false},version:0}`), reloading,
  then clicking the button whose text contains `สร้างใบรายการ`. Byte-identical screenshots across two builds
  (`md5sum` equal) mean the capture is not showing the thing you changed — say "unverified", never quote it
  as proof.
- Deploy targets, the Render blueprint, the Express/`/api` bridge and the env-import flow live in
  `references/deploy.md`; read it before touching hosting.
- **Grid rows do not draw every line the paper form needs.** Row-level `borderBottom` plus
  `lastCell { borderRight: 'none' }` leaves the sub-header cell (`รวมเงิน`) and the summary cells
  (`รวมค่าวัสดุ`, `รวมทั้งสิ้น`) with open edges that print blank. Fix by giving those *cells* their own
  `borderLeft`/`borderTop` (`1.5px solid INK`) — adding a wrapper border or a shadow does not survive the
  print engine, and moving the row does not create a vertical line. Verify per cell with
  `getComputedStyle(cell).borderLeftWidth/borderTopWidth`, not from the preview thumbnail.

## Response shape

Kamin replies in short Thai; report per numbered item, state measured numbers (mm, px, page counts),
and say plainly what is still unverified.

When he says to park the project ("stop bother udtc", "wait", "later") answer in one or two lines
with the current state plus the single open decision, then switch to whatever he raised next. Do not
re-open the parked work, and do not quote his own words back at him as instructions.
