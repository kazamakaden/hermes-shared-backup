# Headless Google auth on a VPS (no browser, IPv6-hostile network)

Everything here was learned driving OAuth from a chat platform with the token stored on the host. The
flow is: user creates a **Desktop app** OAuth client, opens an auth URL, pastes the failed
`http://localhost:1/?code=...` redirect back, and the agent exchanges it. Each trap below silently
looks like "Google is broken" but is a two-line fix.

## 1. Force IPv4 before blaming credentials

Symptom with a *valid* token: every call dies after ~100 s with

```
File ".../httplib2/__init__.py", line 1162, in connect
    sock.connect((self.host, self.port))
TimeoutError: timed out
```

while `curl -4 https://www.googleapis.com/` answers in 0.3 s. Python's resolver returns IPv6 first and
the host has no working IPv6 route, so the socket hangs instead of falling back.

Run every Google client through a wrapper that filters the resolver (do not edit the skill's script):

```python
import runpy, socket, sys
_orig = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _orig(*a, **k) if r[0] == socket.AF_INET]
GAPI = "<skill>/scripts/google_api.py"
sys.argv = [GAPI] + sys.argv[1:]
runpy.run_path(GAPI, run_name="__main__")
```

Same trick for custom scripts using `googleapiclient`; put it above the service build. Verify reachability
first with `curl -4 -s -o /dev/null -w '%{http_code} %{time_total}s\n' https://www.googleapis.com/`.

## 2. The pending OAuth session is single-use

`setup.py --auth-url` writes `~/.hermes/google_oauth_pending.json` (state + PKCE verifier) and deletes it
once a code is exchanged. Reusing an older redirect URL, or authorising a second account with the URL
from the first run, returns:

```
ERROR: No pending OAuth session found. Run --auth-url first.
```

Generate a fresh `--auth-url` per attempt and per account; never re-send a URL that already produced a
successful exchange.

## 3. A long auth URL gets truncated and returns `400 malformed request`

The default scope set (8 scopes, Google Workspace) produces a ~950-character URL. Pasted through a chat
app it is often cut, and Google answers:

```
400. That's an error. The server cannot process the request because it is malformed.
```

Build a short URL yourself with only the scopes the task needs (~380 characters for three) and skip
`setup.py` for the exchange:

```python
from urllib.parse import quote
url = ("https://accounts.google.com/o/oauth2/auth?client_id=" + CLIENT_ID
       + "&redirect_uri=http%3A%2F%2Flocalhost%3A1&response_type=code&scope="
       + quote(" ".join(SCOS), safe="")
       + "&access_type=offline&prompt=consent")
```

Exchange without PKCE (allowed for installed clients):

```bash
curl -4 -sS --max-time 60 -X POST https://oauth2.googleapis.com/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "code=$CODE&client_id=$CID&client_secret=$CSECRET" \
  -d "redirect_uri=http%3A%2F%2Flocalhost%3A1&grant_type=authorization_code"
```

Accept either a bare code or the whole redirect URL (`parse_qs` the `code` parameter, then `unquote` it).
Write the token in the format `google_api.py` already loads:

```json
{"type": "authorized_user", "client_id": "...", "client_secret": "...",
 "refresh_token": "...", "token": "...", "expiry": "<iso8601 Z>",
 "scopes": ["..."], "universe_domain": "googleapis.com"}
```

Confirm the account before declaring success: `GET https://www.googleapis.com/oauth2/v3/userinfo` with
`Authorization: Bearer <access_token>` returns `email` — that is how you prove *which* Google account got
authorised when the user thinks they picked a different one.

## 4. Multiple accounts, one machine

Never overwrite the working token when authorising a second account.

- Keep the default at `~/.hermes/google_token.json` and extras as `~/.hermes/google_token_<account>.json`
  (e.g. `google_token_udontech.json`).
- `google_api.py` resolves the token from `HERMES_HOME`, so select an account per command by pointing that
  variable at a directory whose `google_token.json` is the wanted file (a symlink into it is enough), or
  copy the chosen token into place before the call.
- Back up the previous token before any second-account exchange, and print the `email` afterwards so the
  user can see which identity is active.

## 5. Console steps that people get wrong

- Client type **Desktop app** only. A *Web application* client gives `Error 400: redirect_uri_mismatch`
  because the flow redirects to `http://localhost:1`; Desktop clients accept any loopback port, so the
  `Authorized redirect URIs` screen is irrelevant — create a second client instead of editing URIs.
- Testing mode: the project owner is **not** exempt. Add the exact address that opens the link under
  `https://console.cloud.google.com/auth/audience` → Test users, or publish the app. Then reuse the same
  auth URL; regenerating is unnecessary for a 403.
- "This site can't be reached at localhost:1" is the success state — the `?code=` URL in the address bar is
  the payload. Say this before the user reports it as a failure.
- Name the buttons verbatim (`+ CREATE CREDENTIALS` → `OAuth client ID` → `Application type: Desktop app`
  → `CREATE` → `DOWNLOAD JSON`) and name the wrong choice that caused their error; "create an OAuth client"
  alone gets re-asked three times.
