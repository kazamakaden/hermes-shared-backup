# Reading a Google Doc the user pasted, without working OAuth

Kamin often sends only a `docs.google.com/document/d/<ID>/edit?…` URL with no instruction. The text is
usually reachable in one of two ways; do not open with an auth/setup conversation.

## 1. Anonymous export (works for "Anyone with the link" docs)

```bash
curl -sL -o /tmp/doc.txt -w "%{http_code}\n" \
  "https://docs.google.com/document/d/<ID>/export?format=txt"
```

- **200** → the whole document as plain text (UTF-8 with leading BOM). Read it whole with `read_file`.
- **401** → the doc is not link-shared. `/mobilebasic`, `/preview` and `/export` all answer 401 as well, so
  stop guessing URL variants.

## 2. The host's logged-in Chrome profile

The Google session lives in a Chrome `--user-data-dir` on the HOST (e.g. `/root/nlm-chrome`), not in the
sandbox OAuth token. Dump the rendered page:

```bash
ssh -i /root/.ssh/id_ed25519_full root@172.17.0.1 'timeout 90 google-chrome --headless=new --no-sandbox \
  --disable-gpu --user-data-dir=/root/nlm-chrome --virtual-time-budget=15000 \
  --dump-dom "https://docs.google.com/document/d/<ID>/preview" > /tmp/doc_dump.html'
```

Extract the text in Python:

```python
body = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.S)
txt  = html_lib.unescape(re.sub(r"<[^>]+>", "\n", body))
lines = [l.strip() for l in txt.splitlines() if l.strip()]
```

Interpret `<title>`:

- a real title → you have the document text.
- `การเข้าถึงถูกปฏิเสธ` / "Access denied" → the profile **is** signed in but the doc is not shared with that
  address. The page prints the signed-in address after `คุณลงชื่อเข้าใช้ด้วย <address>`. Report that address and
  ask Kamin to share to it, switch the link to anyone-with-link, or paste the content.
- **Never** press the "ขอสิทธิ์เข้าถึง" (request access) button unasked — it e-mails the document owner.

## 3. When neither path works, check the token before blaming the network

POST `client_id`, `client_secret`, `refresh_token`, `grant_type=refresh_token` to
`https://oauth2.googleapis.com/token`. `HTTP 400 Bad Request` (`invalid_grant`) = the refresh token is
revoked/expired; every `google_token*.json` on the host can be dead at once, so redo OAuth setup Steps 3-5
rather than re-reading the file.

`google_api.py` needs `googleapiclient` in whichever interpreter runs it:
`python3 -m pip install google-api-python-client google-auth-httplib2` (or call the REST API directly with the
bearer token).
