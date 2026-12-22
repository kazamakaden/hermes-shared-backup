# NotebookLM / Gemini Notebook as a grounded-source layer

Use when the user wants a second, citation-bound reader over sources you curated — "add NotebookLM to the
research team", "make a notebook from this digest", "ask the notebook". Google rebranded NotebookLM to
Gemini Notebook; the consumer product still has **no official API**.

## A green `auth check` is not proof the session works

Plain `auth check` prints `Authentication is valid.` from cookie *presence and expiry* alone —
`Token fetch` shows `⊘ skipped`, `Account` shows `unknown` — while every real call answers
`Authentication error: Authentication expired or invalid. … served a signed-out page, and its sign-in
check redirected to accounts.google.com`. A cookie can even carry an expiry a year out and still be
dead server-side. `nlm auth refresh` does not repair it; it re-exercises the same dead session and
fails identically. **Run `nlm list` (or `auth check --test`) before wiring anything, and never report
NotebookLM as connected off the cookie table.**

Treat "the CLI is installed and authenticated" as three separate claims: binary present, cookie file
present, and a call returning data. Only the third one matters to the pipeline.

## What exists (and what does not)

| Route | Reality |
|---|---|
| Consumer notebooklm.google.com | No public API. Any automation is the reverse-engineered `batchexecute` path |
| NotebookLM Enterprise (`v1alpha` on Discovery Engine) | Official REST, but needs a GCP project + `discoveryengine.googleapis.com` + entitlement. Creates notebooks and sources, audio overview — **no chat/query in REST**. Licensed per user from Google Cloud (listed around $9/licence/month with a 15-licence minimum), so it is not a route for a personal account |
| `notebooklm-py` CLI (unofficial) | What actually works on a personal account: notebooks, sources, chat, reports, audio. Treat as unstable third-party |

## Install and wrap

```bash
python3 -m venv /root/.local/venvs/nlm && /root/.local/venvs/nlm/bin/pip -q install notebooklm-py
# console scripts land as: notebooklm, notebooklm-mcp, notebooklm-server  (~53 MB venv)
# keep a thin wrapper on PATH: bin/nlm.sh -> exec /root/.local/venvs/nlm/bin/notebooklm "$@"
```

## Auth: the httpOnly `SID` trap

`nlm auth import-cookies` accepts either a Playwright `{"cookies": [...]}` object or a bare JSON list.
It validates the set locally and refuses with:

```
Error: Missing required cookies: SID
Found cookies: ['SAPISID', '__Secure-3PAPISID', 'AEC', 'OSID', 'NID']
```

**`SID` is httpOnly, so every browser extension that reads `document.cookie` (Cookie-Editor on Chrome,
and anything else built on the JS API) exports an incomplete set.** Getting a file from Chrome that
"looks right" is the default failure. Working routes, in order of least friction:

1. **Firefox + Cookie-Editor** — the WebExtension `browser.cookies` API can read httpOnly, so `SID` is
   included in one export.
2. **Chrome DevTools** → Application → Cookies → the notebooklm origin → copy the `SID` value, then
   hand-compose the object `{"domain": ".google.com", "name": "SID", "value": "…", "path": "/",
   "secure": true, "httpOnly": true}` and append it to the exported list.
3. **Owner logs in on the host through noVNC, then extract the Chrome profile** — the only route proven
   end-to-end here, and the one to offer first when the owner refuses to hand over cookies. Procedure:
   `secret-handling` → `references/headless-browser-login.md`, script
   `scripts/dump_chrome_cookies.py`. Dump the cookies, `nlm auth import-cookies <file>`, then prove it with
   `nlm list`. Cookies never cross chat and no password is ever typed by you.

Never guess or synthesize a `SID`, and never ask the user to paste one into a public channel without
saying once that it is a live credential, then continuing.

A `storage_state.json` imported this way is independent of the browser profile, so the noVNC stack and
Chrome can be torn down immediately after the import; keep the profile directory for a future re-login.
The session dies on Google's side eventually — when `list` starts answering the signed-out error, redo the
noVNC login; do not try to refresh it.

After a successful import, `nlm auth check --test` must show `Token fetch ✓` and `SID cookie ✓`. Delete the
cookie file immediately (`shred -u`), and tell the user the one-line revocation (`nlm auth logout`, or Google
account → sign out of all devices) rather than repeating the warning.

## Working sequence

```bash
nlm auth check                       # Token fetch ✓ before anything else
nlm create "Topic — month year" --json   # id is NESTED: {"notebook": {"id": "…"}}
nlm use <id-or-partial-id>
nlm source add /path/digest.md --type file --title "Digest" --timeout 180
nlm source add https://example.com/report --timeout 180
nlm source list                      # every row must say ready
nlm ask "…question whose answer is in the digest…" --timeout 150
```

- **`create --json` returns `{"notebook": {"id": …}}`** — parsing `id` at the top level yields an empty
  string and every later call silently targets "current notebook".
- Upload text you authored (digest, report) as `--type file`; upload URLs only for sources you have
  already opened, so the notebook is a reader of curated evidence rather than a second search engine.
- **A URL source can come back `error` while the rest are `ready`** (paywalls, JS walls). Report which
  source failed instead of claiming the notebook has N sources; retrying blind risks duplicates.
- `notebooklm source add` on a path that does not exist is ingested as inline text with only a stderr
  warning — check the `source list` row, not the exit code.
- **`-n <id>` works on each subcommand** (`source add -n …`, `source list -n …`, `ask -n …`), so `use` is
  optional when you carry the id; without `--json`, `create` still prints the id in its closing tip line.
- **A negative question is a cheap grounding check with a citable outcome.** Ask whether the sources publish a
  figure the report says does not exist; a reply that cites the press release while stating "no deployment count
  or traffic figure is published" proves the sources were read and confirms the report's caveat in one call.
- **YouTube as a source:** `nlm source add -n <id> --type youtube "https://www.youtube.com/watch?v=<ID>" --timeout 120`
  ingests a public talk and is usually `ready` on the first `source list` (no separate wait loop needed). That makes
  a video's own numeric claims checkable in one call: ask for the figures and read where the citations point —
  `ask -n <id> --new --json` returns the reply text in `answer`, the citations in `references[]`
  (`citation_number`, `cited_text`, `score`), and suggested follow-ups in `next_steps[]`.
- **Studio artifacts:** `nlm generate quiz -n <id> --quantity fewer --difficulty easy --wait --json "<focus>"`
  answers `{"task_id": …, "status": "completed"}`; the artifact then appears in `artifact list -n <id> --json`
  (`type: Quiz`, `status_id: 3`). `artifact get -n <id> <artifact_id> --json` returns metadata only (`found: true`)
  — do not look for the question text there; that is what the export/download subcommand is for.
- **Credential scope:** the imported `storage_state` authenticates the `notebooklm` CLI only. Replaying those
  cookies into another browser (e.g. the browser-harness browser) does not sign it in to `gemini.google.com`: the
  account chooser shows the account as `Signed out` and clicking it loops. The Gemini web app's own features
  (Skills, Canvas, Google Flow) need a signed-in Chrome profile the owner logs into — ask for that login instead
  of injecting the notebook cookies.

## Verify grounding, do not assume it

After sources are `ready`, ask one question whose answer you already know from the digest and check the
reply carries bracketed citations that resolve to those sources. A notebook that answers fluently with no
citations is not grounded, and its output must not be quoted in the report. This check costs one call and
converts "I uploaded the files" into "the sources are actually being read".

## Division of labour to state to the user

Hermes searches and curates (dated URLs, digests) → the notebook holds the evidence and answers with
citations → the report is written from claims that survive both. Do not let the notebook replace web
search: the notebook can only cite what it was given, so a missing source becomes an invisible gap.

## Household rules

- Cookie/credential never in a public channel, never in git; shred the file after import.
- Do not share a notebook publicly without asking.
- If the CLI breaks after a Google-side change, report it as a broken unofficial API and fall back to the
  local digest workflow; do not patch the reverse-engineered calls by guessing.
