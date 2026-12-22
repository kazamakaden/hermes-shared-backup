---
name: google-workspace
description: "Gmail, Calendar, Drive, Docs, Sheets via gws CLI or Python."
version: 1.2.0
author: Nous Research
license: MIT
platforms: [linux, macos, windows]
required_credential_files:
  - path: google_token.json
    description: Google OAuth2 token (created by setup script)
  - path: google_client_secret.json
    description: Google OAuth2 client credentials (downloaded from Google Cloud Console)
metadata:
  hermes:
    tags: [Google, Gmail, Calendar, Drive, Sheets, Docs, Contacts, Email, OAuth]
    homepage: https://github.com/NousResearch/hermes-agent
    related_skills: [himalaya]
---

# Google Workspace

Gmail, Calendar, Drive, Contacts, Sheets, and Docs — through Hermes-managed OAuth and a thin CLI wrapper. When `gws` is installed, the skill uses it as the execution backend for broader Google Workspace coverage; otherwise it falls back to the bundled Python client implementation.

## References

- `references/gmail-search-syntax.md` — Gmail search operators (is:unread, from:, newer_than:, etc.)
- `references/headless-auth-and-ipv4.md` — OAuth from a chat platform against a VPS: forcing IPv4 (the
  `TimeoutError: timed out` killer), single-use pending sessions, the short-URL + manual code exchange for
  `400 malformed request`, multi-account token files, and the console steps users get wrong.
- `references/daily-brief.md` — daily/morning brief procedure: schedule + conflicts + meeting prep + urgent mail from Gmail and Calendar. Load it when the user asks for a morning brief, meeting preparation, or "what's on my calendar and what email needs attention."
- `references/reading-google-docs.md` — reading a `docs.google.com/document/d/<ID>` link the user pasted with no
  working OAuth: anonymous `export?format=txt`, the host Chrome profile `--dump-dom` path, access-denied handling,
  and the dead-refresh-token check.
- `references/notebooklm.md` — NotebookLM / Gemini Notebook as a research agent: which API exists (no consumer API; the only official one is Enterprise via Discovery Engine), installing the unofficial CLI in its own venv, and the httpOnly `SID`
  trap that makes every Chrome cookie export fail `auth import-cookies`.

## Scripts

- `scripts/setup.py` — OAuth2 setup (run once to authorize)
- `scripts/oauth_bypass.py` — the same OAuth flow driven directly through `google_auth_oauthlib` +
  `.docx` → native Google Doc upload; use it when `setup.py` refuses to run (see Host notes).
  Commands: `url` / `code '<pasted URL or code>'` / `check` / `doc <file.docx> --title "..."`
- `scripts/google_api.py` — compatibility wrapper CLI. It prefers `gws` for operations when available, while preserving Hermes' existing JSON output contract.

## First-Time Setup

The setup is fully non-interactive — you drive it step by step so it works
on CLI, Telegram, Discord, or any platform.

Run the setup script with Python from the Hermes environment, not an unrelated
system Python. `--install-deps` syncs Hermes' declared Google extra through PM;
after syncing, restart Hermes and rerun the OAuth command. If Hermes is not
importable, use `hermes setup` first rather than installing packages with pip.

Define a shorthand first:

```bash
GSETUP="python ${HERMES_HOME:-$HOME/.hermes}/skills/productivity/google-workspace/scripts/setup.py"
```

### Step 0: Check if already set up

```bash
$GSETUP --check
```

If it prints `AUTHENTICATED`, skip to Usage — setup is already done.

### Step 1: Triage — ask the user what they need

Before starting OAuth setup, ask the user TWO questions:

**Question 1: "What Google services do you need? Just email, or also
Calendar/Drive/Sheets/Docs?"**

- **Email only** → They don't need this skill at all. Use the `himalaya` skill
  instead — it works with a Gmail App Password (Settings → Security → App
  Passwords) and takes 2 minutes to set up. No Google Cloud project needed.
  Load the himalaya skill and follow its setup instructions.

- **Email + Calendar** → Continue with this skill, but use
  `--services email,calendar` during auth so the consent screen only asks for
  the scopes they actually need.

- **Calendar/Drive/Sheets/Docs only** → Continue with this skill and use a
  narrower `--services` set like `calendar,drive,sheets,docs`.

- **Full Workspace access** → Continue with this skill and use the default
  `all` service set.

**Question 2: "Does your Google account use Advanced Protection (hardware
security keys required to sign in)? If you're not sure, you probably don't
— it's something you would have explicitly enrolled in."**

- **No / Not sure** → Normal setup. Continue below.
- **Yes** → Their Workspace admin must add the OAuth client ID to the org's
  allowed apps list before Step 4 will work. Let them know upfront.

### Step 2: Create OAuth credentials (one-time, ~5 minutes)

Tell the user:

> You need a Google Cloud OAuth client. This is a one-time setup:
>
> 1. Create or select a project:
>    https://console.cloud.google.com/projectselector2/home/dashboard
> 2. Enable the required APIs from the API Library:
>    https://console.cloud.google.com/apis/library
>    Enable: Gmail API, Google Calendar API, Google Drive API,
>    Google Sheets API, Google Docs API, People API
> 3. Create the OAuth client here:
>    https://console.cloud.google.com/apis/credentials
>    Credentials → Create Credentials → OAuth 2.0 Client ID
> 4. Application type: "Desktop app" → Create
> 5. If the app is still in Testing, add the user's Google account as a test user here:
>    https://console.cloud.google.com/auth/audience
>    Audience → Test users → Add users
> 6. Download the JSON file and tell me the file path
>
> Important Hermes CLI note: if the file path starts with `/`, do NOT send only the bare path as its own message in the CLI, because it can be mistaken for a slash command. Send it in a sentence instead, like:
> `The JSON file path is: ~/Downloads/client_secret_....json`

Once they provide the path:

```bash
$GSETUP --client-secret /path/to/client_secret.json
```

If they paste the raw client ID / client secret values instead of a file path,
write a valid Desktop OAuth JSON file for them yourself, save it somewhere
explicit (for example `~/Downloads/hermes-google-client-secret.json`), then run
`--client-secret` against that file.

### Step 3: Get authorization URL

Use the service set chosen in Step 1. Examples:

```bash
$GSETUP --auth-url --services email,calendar --format json
$GSETUP --auth-url --services calendar,drive,sheets,docs --format json
$GSETUP --auth-url --services all --format json
```

This returns JSON with an `auth_url` field and also saves the exact URL to
`~/.hermes/google_oauth_last_url.txt`.

Agent rules for this step:
- Extract the `auth_url` field and send that exact URL to the user as a single line.
- Tell the user that the browser will likely fail on `http://localhost:1` after approval, and that this is expected.
- Tell them to copy the ENTIRE redirected URL from the browser address bar.
- If the user gets `Error 403: access_denied`, send them directly to `https://console.cloud.google.com/auth/audience` to add themselves as a test user.

### Step 4: Exchange the code

The user will paste back either a URL like `http://localhost:1/?code=4/0A...&scope=...`
or just the code string. Either works. The `--auth-url` step stores a temporary
pending OAuth session locally so `--auth-code` can complete the PKCE exchange
later, even on headless systems:

```bash
$GSETUP --auth-code "THE_URL_OR_CODE_THE_USER_PASTED" --format json
```

If `--auth-code` fails because the code expired, was already used, or came from
an older browser tab, it now returns a fresh `fresh_auth_url`. In that case,
immediately send the new URL to the user and have them retry with the newest
browser redirect only.

### Step 5: Verify

```bash
$GSETUP --check
```

Should print `AUTHENTICATED`. Setup is complete — token refreshes automatically from now on.

### Host notes — Hermes-on-VPS without a managed venv

**Force IPv4 or every call looks like an auth failure.** A valid token plus
`TimeoutError: timed out` from `httplib2/__init__.py` in `sock.connect` means Python chose IPv6 and the
host has no IPv6 route; `curl -4` answers in 0.3 s. Wrap the client so `socket.getaddrinfo` returns only
`AF_INET` (recipe in `references/headless-auth-and-ipv4.md`). Never conclude the credentials are bad until
`curl -4 https://www.googleapis.com/` has been tried.

- The system `python3` may have **no pip** (`No module named pip`). Install the Google deps into the
  interpreter Hermes itself runs on: `ls -d /root/.hermes/tools/python-*/bin/python3.*` then
  `$PY -m pip install google-auth-oauthlib google-api-python-client google-auth-httplib2`.
- `setup.py` prints **"Run this script in the Hermes environment; use hermes setup first"** whenever the
  `pm` module is unimportable — it gates `--auth-url` too, not just `--install-deps`. Run it with the
  source on the path instead of reinstalling:
  `cd /root/.hermes/hermes-agent && PYTHONPATH=/root/.hermes/hermes-agent $PY <skill>/scripts/setup.py --auth-url`.
  Installing the deps with pip does NOT satisfy that check by itself.
- **When the hermes-agent source is not even on the visible filesystem** (a container/sandbox runner whose
  only bind mount is `~/.hermes/skills`), the `PYTHONPATH=<hermes-agent>` workaround is impossible. Drive the
  flow yourself instead of fighting the gate: `scripts/oauth_bypass.py` builds the consent URL from
  `~/.hermes/google_client_secret.json` (redirect_uri `http://localhost:1`), exchanges the pasted code, and
  writes `~/.hermes/google_token.json` in the same `Credentials.to_json()` shape `google_api.py` reads. The
  scope set is whatever the script declares — ask only for what the job needs (`drive.file` + `documents`
  is enough to create Docs).
- **Set `OAUTHLIB_RELAX_TOKEN_SCOPE=1` before the exchange, not after.** With `include_granted_scopes`
  (or when the account previously granted wider scopes) Google returns the full granted set — gmail, calendar,
  full drive — and oauthlib raises `Warning: Scope has changed from …` from `fetch_token`, *after* Google has
  already burned the code. The token response is fine; the raise is the only failure. Export the env var at
  the top of the bypass script (`os.environ.setdefault(...)` before importing the Flow) — otherwise the user
  must click a brand-new link for nothing.
- **Persist the PKCE verifier between the two steps.** `Flow.authorization_url()` autogenerates a
  `code_challenge`; the verifier lives on the Flow object, so a fresh process cannot exchange the code. Save
  `flow.code_verifier` beside the pending state at `url` time and pass `code_verifier=` to `fetch_token`.
- **A `.docx` becomes a native Google Doc on upload** — `files().create(body={'name':…, 'mimeType':
  'application/vnd.google-apps.document'}, media_body=MediaFileUpload(path, mimetype=<docx mime>))` converts
  it and returns `webViewLink`; no separate import call. Read the returned link back before telling the user
  it exists — an unauthenticated run produces no link at all, so say "still not uploaded" instead of wording
  it as done.
- The installed `setup.py` in some builds takes **no** `--services` / `--format` flags (only `--check`,
  `--check-live`, `--client-secret`, `--auth-url`, `--auth-code`, `--revoke`, `--install-deps`). Verify with
  `--help` before promising a narrow scope set; `--auth-url` prints the bare URL and always asks for the
  full scope list with PKCE, and the pending session lives in `~/.hermes/google_oauth_pending.json` — so
  `--auth-code` must run with the same interpreter **and** the same `PYTHONPATH`, or the exchange fails.
- **Client type must be `Desktop app`.** A `Web application` client yields
  `Error 400: redirect_uri_mismatch` because the flow redirects to `http://localhost:1`; Desktop clients
  accept any loopback port, so nothing needs registering. Do not walk the user through the "Authorized
  redirect URIs" screen — have them create a second Desktop client (30 s) instead.
- **`Error 403: access_denied` = consent screen still in Testing.** The project owner is *not* exempt: add
  the exact account that opens the link at https://console.cloud.google.com/auth/audience → Test users →
  Add users (or Publish app), wait ~1 min, then reuse the SAME auth URL — no need to regenerate it.
- Users read "site can't be reached at localhost:1" as a failure. It is the intended end state; the
  `?code=` URL in the address bar is what gets pasted back.
- When explaining console steps to a non-native English speaker, name the exact buttons ("+ CREATE
  CREDENTIALS → OAuth client ID → Application type: Desktop app → CREATE → DOWNLOAD JSON") and say which
  wrong choice caused the error — generic "create an OAuth client" instructions get re-asked.

### Notes

- Token is stored at `~/.hermes/google_token.json` and auto-refreshes.
- Pending OAuth session state/verifier are stored temporarily at `~/.hermes/google_oauth_pending.json` until exchange completes.
- If `gws` is installed, `google_api.py` points it at the same `~/.hermes/google_token.json` credentials file. Users do not need to run a separate `gws auth login` flow.
- To revoke: `$GSETUP --revoke`

## Usage

All commands go through the API script. Set `GAPI` as a shorthand:

```bash
GAPI="python ${HERMES_HOME:-$HOME/.hermes}/skills/productivity/google-workspace/scripts/google_api.py"
```

### Gmail

```bash
# Search (returns JSON array with id, from, subject, date, snippet)
$GAPI gmail search "is:unread" --max 10
$GAPI gmail search "from:boss@company.com newer_than:1d"
$GAPI gmail search "has:attachment filename:pdf newer_than:7d"

# Read full message (returns JSON with body text)
$GAPI gmail get MESSAGE_ID

# Send
$GAPI gmail send --to user@example.com --subject "Hello" --body "Message text"
$GAPI gmail send --to user@example.com --subject "Report" --body "<h1>Q4</h1><p>Details...</p>" --html
$GAPI gmail send --to user@example.com --subject "Hello" --from '"Research Agent" <user@example.com>' --body "Message text"

# Reply (automatically threads and sets In-Reply-To)
$GAPI gmail reply MESSAGE_ID --body "Thanks, that works for me."
$GAPI gmail reply MESSAGE_ID --from '"Support Bot" <user@example.com>' --body "Thanks"

# Labels
$GAPI gmail labels
$GAPI gmail modify MESSAGE_ID --add-labels LABEL_ID
$GAPI gmail modify MESSAGE_ID --remove-labels UNREAD
```

### Calendar

```bash
# List events (defaults to next 7 days)
$GAPI calendar list
$GAPI calendar list --start 2026-03-01T00:00:00Z --end 2026-03-07T23:59:59Z

# Create event (ISO 8601 with timezone required)
$GAPI calendar create --summary "Team Standup" --start 2026-03-01T10:00:00-06:00 --end 2026-03-01T10:30:00-06:00
$GAPI calendar create --summary "Lunch" --start 2026-03-01T12:00:00Z --end 2026-03-01T13:00:00Z --location "Cafe"
$GAPI calendar create --summary "Review" --start 2026-03-01T14:00:00Z --end 2026-03-01T15:00:00Z --attendees "alice@co.com,bob@co.com"

# Delete event
$GAPI calendar delete EVENT_ID
```

### Calendar — recurring schedules created directly

When the user's schedule is a repeating weekly grid, create it through the API instead of `calendar create`
per instance:

- Body needs `"recurrence": ["RRULE:FREQ=WEEKLY;BYDAY=MO,WE,FR;UNTIL=<end-of-term>Z"]`, an explicit
  `"timeZone"` on both `start` and `end`, and `"reminders": {"useDefault": false, "overrides": [{"method":
  "popup", "minutes": N}]}` so the phone actually nudges them.
- Blocks that cross midnight (22:30-06:15 sleep) must roll `end` to the next day; the API rejects
  `end <= start` exactly like calendar clients drop it.
- **Dedupe before inserting:** list the target week first, collect existing `summary` values, and skip those
  titles. Re-running an import otherwise doubles every block.
- Prove it landed: re-list with `timeMin`/`timeMax` for the first week and count *expanded* occurrences
  (`singleEvents=True`), not just the number of inserts.
- Dry-run mode that prints `title | weekday start-end | BYDAY` before any write saves a wrong-spec import.

### Calendar without OAuth — importable `.ics` fallback

When `setup.py --check` is not `AUTHENTICATED` and the user wants their schedule in their *own* Google Calendar now, do not stall on the Cloud-Console OAuth flow and never imply events landed in their calendar.

- State the truth in one line: nothing is authorised on this machine, so nothing was written to their calendar (this is the answer to "are you sure you checked?").
- Build a real `.ics` instead: `BEGIN:VCALENDAR` + a `VTIMEZONE` for the user's zone + one `VEVENT` per block. Repeating blocks get `RRULE:FREQ=WEEKLY;BYDAY=MO,WE,FR;UNTIL=<end-of-term>Z`; every block gets a `VALARM` (`TRIGGER:-PT10M`) so the phone actually nudges them.
- Validate by parsing, not by eye: `pip install icalendar`, `Calendar.from_ical(...)`, count VEVENTs against the spec, and assert every event has DTSTART/DTEND/SUMMARY/UID. An `.ics` that silently drops events is worse than no file.
- Give both import paths: desktop `calendar.google.com → Settings → Import & export`; mobile = tap the `.ics` attachment → open with Google Calendar.
- Offer the upgrade rather than forcing it: "to have me create/edit events directly you need a one-time authorisation" — then run Steps 2-5.
- Generator for recurring schedules: `daily-time-budget-planning` → `scripts/build_schedule_ics.py` (JSON spec in, validated `.ics` out).

### Drive

```bash
# Search existing files
$GAPI drive search "quarterly report" --max 10
$GAPI drive search "mimeType='application/pdf'" --raw-query --max 5

# Get metadata for a single file
$GAPI drive get FILE_ID

# Upload a local file (auto-detects MIME type)
$GAPI drive upload /path/to/report.pdf
$GAPI drive upload /path/to/image.png --name "Logo.png" --parent FOLDER_ID

# Download (binary files download as-is; Google-native files export to a
# sensible default — Docs→pdf, Sheets→csv, Slides→pdf, Drawings→png)
$GAPI drive download FILE_ID
$GAPI drive download DOC_ID --output ~/doc.pdf
$GAPI drive download DOC_ID --export-mime text/plain --output ~/doc.txt

# Create a folder
$GAPI drive create-folder "Reports"
$GAPI drive create-folder "Q4" --parent FOLDER_ID

# Share
$GAPI drive share FILE_ID --email alice@example.com --role reader
$GAPI drive share FILE_ID --email alice@example.com --role writer --notify
$GAPI drive share FILE_ID --type anyone --role reader        # anyone with link
$GAPI drive share FILE_ID --type domain --domain example.com --role reader

# Delete — defaults to trash (reversible). Use --permanent to skip the trash.
$GAPI drive delete FILE_ID
$GAPI drive delete FILE_ID --permanent
```

### Contacts

```bash
$GAPI contacts list --max 20
```

### Sheets

```bash
# Create a new spreadsheet
$GAPI sheets create --title "Q4 Budget"
$GAPI sheets create --title "Inventory" --sheet-name "Stock"

# Read
$GAPI sheets get SHEET_ID "Sheet1!A1:D10"

# Write
$GAPI sheets update SHEET_ID "Sheet1!A1:B2" --values '[["Name","Score"],["Alice","95"]]'

# Append rows
$GAPI sheets append SHEET_ID "Sheet1!A:C" --values '[["new","row","data"]]'
```

### Docs — reading a Doc link the user pasted (no OAuth needed)

Kamin often sends only a `docs.google.com/document/d/<ID>/edit?…` URL with no instruction. Do not open with
an auth/setup conversation: try `curl -sL "https://docs.google.com/document/d/<ID>/export?format=txt"` first
(200 = full text, 401 = not link-shared), then dump the page through the host's logged-in Chrome profile
(`--user-data-dir=/root/nlm-chrome --dump-dom …/preview`). Full recipe, the access-denied handling and the
"do not request access unasked" rule: **`references/reading-google-docs.md`**.

### Docs

```bash
# Read (a tabbed Doc returns a "tabs" array; single-tab and legacy Docs also return "body")
$GAPI docs get DOC_ID
$GAPI docs get DOC_ID --tab TAB_ID     # read one tab of a tabbed Doc

# Create a new Doc (optionally seeded with body text)
$GAPI docs create --title "Meeting Notes"
$GAPI docs create --title "Draft" --body "First paragraph..."

# Append text to the end of an existing Doc
$GAPI docs append DOC_ID --text "Additional content to append"
$GAPI docs append DOC_ID --tab TAB_ID --text "..."   # --tab required when the Doc has multiple tabs
```

## Output Format

All commands return JSON. Parse with `jq` or read directly. Key fields:

- **Gmail search**: `[{id, threadId, from, to, subject, date, snippet, labels}]`
- **Gmail get**: `{id, threadId, from, to, subject, date, labels, body}`
- **Gmail send/reply**: `{status: "sent", id, threadId}`
- **Calendar list**: `[{id, summary, start, end, location, description, htmlLink}]`
- **Calendar create**: `{status: "created", id, summary, htmlLink}`
- **Drive search**: `[{id, name, mimeType, modifiedTime, webViewLink}]`
- **Drive get**: `{id, name, mimeType, modifiedTime, size, webViewLink, parents, owners}`
- **Drive upload**: `{status: "uploaded", id, name, mimeType, webViewLink}`
- **Drive download**: `{status: "downloaded", id, name, path, mimeType}`
- **Drive create-folder**: `{status: "created", id, name, webViewLink}`
- **Drive share**: `{status: "shared", permissionId, fileId, role, type}`
- **Drive delete**: `{status: "trashed" | "deleted", fileId, permanent}`
- **Contacts list**: `[{name, emails: [...], phones: [...]}]`
- **Sheets get**: `[[cell, cell, ...], ...]`
- **Sheets create**: `{status: "created", spreadsheetId, title, spreadsheetUrl}`
- **Docs create**: `{status: "created", documentId, title, url}`
- **Docs append**: `{status: "appended", documentId, inserted_at, characters}`

## Rules

1. **Never send email, create/delete calendar events, delete Drive files, share files, or modify Docs/Sheets without confirming with the user first.** Show what will be done (recipients, file IDs, content, share role) and ask for approval. For `drive delete`, prefer the default trash (reversible) over `--permanent`.
2. **Check auth before first use** — run `setup.py --check`. If it fails, guide the user through setup.
3. **Use the Gmail search syntax reference** for complex queries — load it with `skill_view("google-workspace", file_path="references/gmail-search-syntax.md")`.
4. **Calendar times must include timezone** — always use ISO 8601 with offset (e.g., `2026-03-01T10:00:00-06:00`) or UTC (`Z`).
5. **Respect rate limits** — avoid rapid-fire sequential API calls. Batch reads when possible.
6. **Not authorised is not a dead end** — for a calendar/timetable request, deliver an importable `.ics` (see "Calendar without OAuth") in the same turn instead of ending on "set up OAuth first", and say plainly that nothing reached their account yet.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `NOT_AUTHENTICATED` | Run setup Steps 2-5 above |
| `HTTP Error 400: Bad Request` from `oauth2.googleapis.com/token` | Refresh token revoked/expired (`invalid_grant`) — redo Steps 3-5; to read a pasted Doc link meanwhile use "Reading a Doc link the user pasted" |
| `REFRESH_FAILED` | Token revoked or expired — redo Steps 3-5 |
| `HttpError 403: Insufficient Permission` | Missing API scope — `$GSETUP --revoke` then redo Steps 3-5 |
| `AUTHENTICATED (partial)` or "Token missing scopes" | New write capabilities (Drive write/delete, Docs create/edit) require re-authorization. `$GSETUP --revoke` then redo Steps 3-5 to grant the upgraded scopes. |
| `HttpError 403: Access Not Configured` | API not enabled — user needs to enable it in Google Cloud Console |
| `ModuleNotFoundError` | Run `$GSETUP --install-deps`, or pip-install into the interpreter Hermes itself runs on |
| `TimeoutError: timed out` in `httplib2` `sock.connect` | IPv6 route missing, not bad credentials — force `AF_INET` (see `references/headless-auth-and-ipv4.md`) |
| `ERROR: No pending OAuth session found` | Pending session was already consumed — run `--auth-url` again for this attempt/account |
| `Warning: Scope has changed from …` during `fetch_token` | Granted scope set is wider than requested — set `OAUTHLIB_RELAX_TOKEN_SCOPE=1` and redo `auth-url` (that code is spent) |
| `400 malformed request` when opening the auth URL | URL truncated (8-scope URLs are ~950 chars) — build a short 3-scope URL and exchange with `curl -4` |
| Advanced Protection blocks auth | Workspace admin must allowlist the OAuth client ID |

## Revoking Access

```bash
$GSETUP --revoke
```
