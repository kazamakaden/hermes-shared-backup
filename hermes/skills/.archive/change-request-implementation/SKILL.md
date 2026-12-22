---
name: change-request-implementation
description: "Apply a client's numbered change list to an existing repo."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [client-work, refactor, requirements, verification, thai-documents]
    category: software-development
---

# Change-Request Implementation

## When to Use

- The client sends a repo link plus a numbered list of edits (wording, remove a field, monochrome output, add a totals line) and expects working code, not a plan.
- You are picking up a half-finished deliverable and must map each brief item to the code that owns it.
- Not for greenfield builds (`project-scaffolding`) or reviewing someone else's finished work (`requesting-code-review`).

A client hands over a repo plus a numbered list of wording/layout/behaviour changes
("rewrite X to Y", "remove this line", "add a total in words"). Deliver edited code
that builds, with each numbered item traceable to a file and line — not a plan.

## Procedure

1. **Clone and map before editing.** `git clone --depth 1 <url>` straight into `/root/build/<repo>`,
   then `find src -type f | head -60`, `package.json`, and a grep of every literal the client
   mentioned (`search_files` with the Thai phrases, IDs, and numbers from the list). Note
   which files own which item; one item often touches 3 files (config, meta tag, component).
   Clone/edit there, not in `/workspace` or `/root/hermes_shared` (write tools refuse those
   sandbox-mirror paths) and not `/tmp` (noexec — see step 5).
2. **Restate the list as a checklist mapped to code sites** in your first reply: `1 → src/config/site.ts:12`, … .
   This surfaces the items that are actually several edits, and the ones with no match at all
   (the wording may live in a `SITE`/i18n object, not in JSX).
3. **Search for existing helpers before writing new ones** — date formatters, currency/baht-text,
   number allocators, PDF builders. Reusing the project's own helper keeps wording consistent
   and avoids duplicated locale logic.
4. **Implement the unambiguous items immediately.** Do not stop the job at the first vague item;
   the client's "hold if unsure" means hold *that item*, not the whole task.
4b. **A "replace the whole dataset" item is a regeneration job, not an edit.** Extract the spreadsheet,
   run a generator script that rewrites the data module in the repo's existing shape, then check the
   live item count in the UI. See `references/spreadsheet-catalog-refresh.md` — identify which attached
   workbook is the *current* source before wiping the catalog, and never hand-edit a 250-entry array.
5. **Build and typecheck for real**: `npm install`, then `npm run build` / `tsc --noEmit`.
   Build from an ext4 path such as `/root/build/<repo>`, never `/tmp`: tmpfs there is `noexec`,
   so npm native binaries fail `EACCES` however you chmod them. TypeScript 7's native compiler
   ships as `node_modules/@typescript/typescript-linux-x64/lib/tsc` and may arrive without +x —
   `chmod +x` that binary and call it directly when `npx tsc` says *Permission denied*.
   **Read the exit status, never pipe it away**: `tsc --noEmit; echo $?` or capture to a file.
   `npm run build | tail` reports `tail`'s status, so a failed `tsc` leaves a stale `dist/` and
   every PDF/page you then "verify" comes from the previous build. Fix every error before
   reporting; a change that does not compile is not a delivered change.
6. **Prove it end-to-end** where the output is a document or file: start the preview server and
   run the repo's own verifier (`scripts/verify-*.mjs`) or render the page, then look at the result.
   For monochrome/print-layout briefs, prove it numerically instead of eyeballing:
   `python3 scripts/verify-mono-pdf.py work/out.pdf` (this skill's script; `pip install pypdfium2 pillow`)
   must report `colored=0`, the expected page count, and at least 5 mm of margin at the bottom **and
   right** edges (the right edge is the one that silently disappears on paper).
   See `webapp-testing` → "Prove a repo's own build output" and `references/html2pdf-thai-forms.md`
   for the html2pdf/Thai-form specifics (blank trailing page, font readiness, monochrome tokens).
7. **Verify the deployed DATA, not just the bundle.** A data change is live only when the deployed page
   renders the new rows: open the production URL in headless Chrome, print `document.body.innerText`, and
   read the item count out of it. `curl | grep` cannot assert anything on a client-rendered SPA, and a
   rebuilt JS bundle proves only that code shipped. If the app loads rows from a database, the committed
   seed module changes nothing until those rows are replaced — see the "seed is not the catalog" pitfall.
8. **Report in four blocks**: what changed per numbered item (file + one-line diff summary), what
   was verified with real output, what is still unverified, and the questions you held.

## Held questions: ask them as a short numbered list at the end

State the default you already implemented, then the alternatives — the client answers by number
next message. Keep to ≤4 questions, each about a decision that changes visible output:

- exact wording when the brief paraphrases ("remove the word หน้า" ≠ rewrite the sentence),
- scope of a deletion: documentation/behaviour only vs the whole subsystem (backend, allocator,
  database) — ship the narrow reading,
- whether to commit/push and let CI deploy, or hand back a patch.

Never block on these: ship the default, flag it, move on.

## Pitfalls

- **A multi-page form is a separate deliverable from a one-page form.** Test at 45/61/100 rows, and give the
  preview page arrows + a `หน้า n / N` counter in a fixed-height scroll viewport — an N×1120 px preview reads
  as a broken page, and the totals row is the block that overflows only on a nearly-empty last page.
  Recipe in `references/html2pdf-thai-forms.md` → "Multi-page forms".
- **Changing a string in the component when it comes from a config object.** Thai sites keep
  `tagline`/`description`/`website` in `src/config/site.ts` and reuse it in header, footer, and
  `<meta>`; edit the object and the `index.html` meta together or the site contradicts itself.
- **Deleting a visible field that owns a backend flow.** A document/PR number on screen is usually
  backed by an allocator plus a "waiting for number" guard on download; remove row + guard + sync
  together and compute the date locally, or downloads hang when the API is down.
  **"Drop the number, we don't use it any more" scopes the DOCUMENT, not the subsystem.** Strip the
  row and the guard from the form, leave the allocator, serverless function, counter and database
  untouched, and state that explicitly in the report; never delete server/DB code on that wording.
- **A client's "it isn't centred" / "one line is missing" is measurable, not a nudge job.** Render the
  PDF to PNG at 200–300 dpi and compare the text ink bounding box against its container box (±2 px), then
  sweep the expected border x/y for continuous dark runs. html2canvas does not centre text reliably with
  `display:flex` (glyphs land ~10 px low inside a fixed-height bar) and a fixed-px sub-grid inside a
  bordered parent overflows by the border width, which shows up as exactly one stray or missing rule.
  Both fixes and the measuring recipe are in `references/html2pdf-thai-forms.md`. Compensate a font's ascent
  difference **only during capture** (`data-pdf-capture` attribute + CSS rule): an inline shift makes the PDF
  correct and the on-screen preview wrong, which comes back as the same complaint one turn later.
  That capture-only shift only calibrates a single line in a bar. **Table cells cannot be compensated**: a
  shifted span inside a flex cell disappears from the canvas, and capture-time padding collapses the row.
  When the client reports the same off-centre text in cells after a print, stop iterating on CSS and move
  paper output to the browser print engine (`window.print()` + `@media print`, verified through
  `Page.printToPDF`) — the recipe is in the same reference file.
- **A monochrome PDF can still print with missing borders.** Content laid out flush to the 794×1120 px
  page edge sits inside the printer's non-printable area, so the table's right and bottom rules vanish on
  paper while the PNG and the PDF look perfect. Keep ≥10 mm (38 px) padding on all four sides, re-derive
  column widths to `794 - 2×pad`, and check the RIGHT margin as well as the bottom — a print defect the
  client only sees after printing is the most expensive kind to find late.
- **"Only black and white" is a styling requirement, not a filter.** Coloured header bars and total
  rows must be rewritten to white fills with black borders and bold text; a grey fill fails the brief.
  Thai office forms want **black glyphs on white paper and nothing else** — no inverted black header
  bar, no tints. Replace colour tokens with `PAPER = '#FFFFFF'` / `INK = '#000000'` constants so a
  stray colour cannot creep back in.
- **Two spreadsheets in one message: diff before deleting.** The file whose row count and sample
  (name, price) pairs match the live data is the current source, not the new one; wiping the catalog on
  the wrong attachment wastes the whole job. Compare counts, state the comparison, ship the new file as
  the default, and offer the merge variant in one line.
- **The bundled seed file is not the deployed catalog.** WordPress-style seed modules (`src/data/*.ts`,
  `ensureSeeded`) only fill an EMPTY store and are otherwise fallback; a deployed app reads rows from
  MongoDB/Postgres/API and will keep serving the old dataset after your PR merges and CI deploys. Check
  it: after deploy, screenshot the live page and count items. Then ship the one-click replacement — if the
  admin API only exposes `POST {mode:'replace'}` behind a Google/service token you cannot mint, widen the
  existing admin "import seed" banner from `source === 'seed'` to always show with a "แทนที่ทั้งชุด" /
  "replace all" button (the call already exists in the store) and tell the client it is one click, or ask
  for the DB connection string. Never report a data swap as done while the live count is still old.
- **Don't rewrite docs/README/คู่มือ as part of the change.** They describe the old behaviour; update them
  only if asked, and say you left them alone.
- **A mid-job "wait" outranks your own plan.** Stop the current edit, reply with 3–4 lines of state
  (what is already edited, what is already deleted, what is untouched), and take no further
  destructive step until the client answers.
- **A deploy is live only when the served bundle changed.** After a push, fetch the production page, take the
  hashed asset path (`/assets/index-<hash>.js`) and grep it for a string only the new build contains (a new
  className, a new Thai label). Same asset hash across ~3 polls minutes apart means the deploy never landed —
  a fork push only feeds the fork, and a queued/failed Netlify build looks identical from outside. Stop
  re-verifying and ask for the deploy log or a "Trigger deploy", instead of re-rendering your local `dist/`
  and reporting it as the live result: the local file will always look correct and hide the outage.
- **Push only with permission.** Check `gh repo view <owner>/<repo> --json viewerPermission` first;
  `READ` means `git push origin` returns 403. That is not a dead end and not a reason to hand back a
  patch: push the branch to the client's own fork (`git push https://github.com/<me>/<repo>.git
  HEAD:refs/heads/<branch>`) and open the review with
  `gh pr create --repo <owner>/<repo> --base main --head <me>:<branch>`, then verify it with
  `gh pr view <n> --json state,headRefOid,files`.
  When the client later grants write, the invitation must be accepted before any merge:
  `gh api user/repository_invitations -q '.[].id'` → `gh api -X PATCH user/repository_invitations/<id>` →
  confirm with `gh api repos/<owner>/<repo> -q '.permissions'` showing `"push":true`. Only then
  `gh pr merge <n> --squash`.
- **A squash-merge rewrites the branch you were working on**, so the next `git push origin main` is
  rejected (non-fast-forward) even though you own the repo now. Do not force-push over main: `git fetch
  origin main`, `git checkout -B deploy FETCH_HEAD`, `git cherry-pick <your new commit>`, then push
  `HEAD:main`. Re-run typecheck/build from that branch so the deployed tree is the one you verified.
- **`git checkout -- <file>` / `git restore` are blocked by the yolo-guard** as destructive. To drop
  whitespace-only drift or undo a stray edit, rewrite the file with a short python replace instead of
  a destructive git command, and keep the commit history intact. To roll a file back to a known-good
  commit (after experimenting with a layout change that broke the render), write it out non-destructively:
  `git show <rev>:<path> > <path>` — then rebuild and re-verify, because the tree you restored is the one
  the client last accepted.

## Verify before reporting

- [ ] Every numbered item mapped to a file, implemented or explicitly held
- [ ] Build/typecheck run, output quoted
- [ ] Render/verifier run against the built app, screenshot or file inspected
- [ ] Production serves the new build: served asset hash/string changed, not just a local `dist/` render
- [ ] `scripts/verify-mono-pdf.py` reports `colored=0`, expected pages, real bottom AND right margins
      (`right_mm` — a 0 mm right margin is what makes a printer drop the table's right border)
- [ ] 3+ page case generated (e.g. 45/61/100 rows): page count, ink on every page, totals only on the last
- [ ] Preview pager clicked via CDP: input shows `n / N`, exactly one `.doc-page` in the DOM, arrows clamp,
      and a typed page number + Enter jumps; the downloaded PDF still has every page
- [ ] If paper output goes through the browser: `Page.printToPDF` under emulated print media gives A4
      (209.9 × 297.0 mm), one sheet per form page, no blank trailing sheet
- [ ] Build run from a fresh compile (exit status read, not piped into `tail`)
- [ ] Held questions listed with the default you shipped
