# NotebookLM (rebranded "Gemini Notebook") — wiring it into the stack

Load when the user asks to add NotebookLM / Gemini Notebook as a research agent, or wants source-grounded
Q&A, audio overviews or report generation on a curated set of documents.

## What actually exists (check before promising anything)

| Route | Reality |
|---|---|
| Consumer NotebookLM / Gemini Notebook (`notebooklm.google.com`, `notebook.google.com`) | **No public API.** No key, no endpoint, nothing to buy. |
| **Enterprise** via Discovery Engine | Real REST API: `https://<loc>-discoveryengine.googleapis.com/v1alpha/projects/<PROJECT_NUMBER>/locations/<LOC>/notebooks` with `notebooks.create`, `sources:batchCreate`, `sources:uploadFile`. Needs a GCP project with `discoveryengine.googleapis.com` enabled plus Enterprise entitlement. **REST covers notebooks, sources and audio only — chat/query is not exposed.** |
| **Unofficial client** `notebooklm-py` | Drives the web service over `batchexecute` with a browser session. Not a supported API: Google can break it silently (the same class of failure as any undocumented endpoint). |

Say the trade-off out loud instead of implying Google ships an official free API. If the user has no GCP
project and no Enterprise licence, the unofficial client is the only programmable route, and its cost is
dependence on undocumented endpoints.

## Installing the unofficial client (isolated venv, ~55 MB)

```bash
python3 -m venv /root/.local/venvs/nlm
/root/.local/venvs/nlm/bin/pip install notebooklm-py
/root/.local/venvs/nlm/bin/notebooklm --version      # 0.8.6 at the time of writing
```

It installs three binaries: `notebooklm` (CLI), `notebooklm-mcp` (MCP server) and `notebooklm-server` (local
HTTP). Use a dedicated venv — never the Hermes interpreter, so an upgrade cannot disturb Hermes. A one-line
host wrapper keeps call sites stable:

```bash
#!/usr/bin/env bash
set -uo pipefail
BIN=/root/.local/venvs/nlm/bin/notebooklm
[ -x "$BIN" ] || { echo "notebooklm CLI not installed" >&2; exit 3; }
exec "$BIN" "$@"
```

Core commands: `login`, `list`, `create "title"`, `use <id>`, `ask "question"`, `auth check [--test]`,
`auth import-cookies <json>`, `auth logout`, `--storage PATH`, `-p <profile>`, `--backend web|android`.

## Auth: the httpOnly trap (this is the step that fails)

`auth import-cookies` accepts a Playwright `storage_state` object (`{"cookies": [...]}`) **or** a bare JSON
list of cookie objects. It then filters by domain allowlist and validates that the NotebookLM-required
cookies are present.

**A cookie export taken from Chrome via a browser extension is incomplete and will be rejected with
`Error: Missing required cookies: SID`.** Mechanism, not bad luck: `SID` is an `httpOnly` cookie, JavaScript
cannot read httpOnly cookies, so any extension that builds its export from `document.cookie` (Cookie-Editor
and every sibling) never has it — the file arrives with `SAPISID`, `__Secure-1PSID`, `__Secure-3PSID`,
`OSID`, `NID`, `AEC` and still fails. Chrome 127+ App-Bound Encryption makes partial reads common too.

Ways to a complete cookie set, cheapest first:

1. **Export from Firefox with Cookie-Editor.** Firefox's WebExtension `browser.cookies` API returns httpOnly
   cookies, so `SID` is included. Open the notebook site in Firefox while signed in, export JSON, import.
2. **Copy `SID` by hand from Chrome DevTools.** F12 → Application → Cookies → the notebook origin (also check
   `.google.com`) → copy the `value` of `SID` → the user pastes just `SID=<value>` in chat and the agent adds
   `{"domain": ".google.com", "name": "SID", "value": "...", "path": "/", "secure": true, "httpOnly": true}`
   to the existing array. One value, no full re-export.
3. **`notebooklm login`** with a real browser on the machine — Playwright saves a complete storage state and
   no export is needed. Needs a display or a headed browser; a headless VPS cannot complete the Google sign-in
   itself, and the agent must never type the password.

## Import safely

Cookie JSON is live account access. Wrap the import so validation, verification and deletion are one step:

```bash
# 1) shape check: list or {"cookies": [...]}, non-empty, at least one google.com domain
# 2) notebooklm auth import-cookies "$FILE"
# 3) notebooklm auth check --test
# 4) shred -u "$FILE"   (fallback: rm -f)
```

- Refuse to import when the shape check fails; report the missing cookie name instead of guessing.
- `shred` the file as soon as the import attempt finishes, **including on failure** — a rejected export is
  still a credential at rest.
- When the user pastes or attaches cookies in a chat thread, say **once** that they are exposed (delete the
  message; Google Account → Security → sign out of all devices invalidates the whole set), then continue.
  Do not repeat the warning every turn.
- Revoke when done experimenting: `notebooklm auth logout`.

## Operating rules

- NotebookLM reads *the sources you give it*. Keep the team's own pipeline as the citation source of truth:
  curate sources and digests first (`research/<slug>.digest.md`), then hand them to NotebookLM for Q&A/audio.
- Never share a notebook publicly without asking.
- If the CLI breaks after a Google-side change, treat it as an undocumented-endpoint regression: report it and
  fall back to the manual path (the user uploads the digest in the web UI) instead of reverse-engineering
  new RPC ids.
- Budget: the client itself is free; the enterprise route is not. There is no per-token bill for NotebookLM use,
  which is exactly why it is worth wiring next to a paid API stack.
