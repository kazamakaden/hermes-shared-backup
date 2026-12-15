---
name: web-scraping
description: "Scrape sites into structured data, reliably."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [scraping, crawler, playwright, requests, jsonl, pagination, extraction]
---

# Web Scraping

Get structured rows out of a site without hammering it or lying to yourself
about the count. Prefer an API, then static HTML, then a real browser.

## When to Use

- "Collect all N listings / prices / papers / jobs from this site."
- A page must become a CSV/JSON dataset for analysis.
- A recurring monitor needs a scraper rather than a manual visit.

## Workflow

### 1. Find the cheapest working path

1. **Official API or export** — check `/api`, sitemap, RSS, CSV download.
2. **JSON behind the page** — open DevTools → Network → XHR, reload, look for
   the request that returns the data. Calling that endpoint directly is 10×
   more stable than parsing HTML.
3. **Static HTML** — `curl` the URL; if the data is in the response,
   `requests` + `selectolax`/`bs4` is enough.
4. **Rendered app** — only then Playwright (or `browser_exec` if a logged-in
   session already exists).

Check `robots.txt` and the Terms before crawling at volume. Public data, gentle
rate, identified user agent; no login walls, no CAPTCHA solving.

### 2. Define the schema first

Write down the fields you want and their types before writing a selector:

```python
RECORD = {"id": str, "title": str, "price": float, "currency": str,
          "listed_at": str, "url": str}
```

A stable `id` (from the URL or a data attribute) is what lets you dedupe and
resume. Without it you cannot tell a re-run from a duplicate.

### 3. Parse one page, by hand

Pull one page, save it to disk, and iterate selectors against the saved copy.
Run the parser twice and diff the output — non-deterministic output means you
are scraping layout, not data.

```python
import requests
from selectolax.parser import HTMLParser
r = requests.get(url, headers={"User-Agent": "research-bot/1.0 (+contact)"}, timeout=20)
r.raise_for_status()
text = r.text
cards = HTMLParser(text).css("div.listing")
```

Table on the page? `pandas.read_html(text)` handles simple ones; JSON-LD in
`<script type="application/ld+json">` is often the cleanest source of truth.

### 4. Paginate and persist incrementally

Append each batch to a JSONL file as you go — a crash at page 40 must not lose
39 pages.

```python
import json
with open("out.jsonl", "a", encoding="utf-8") as f:
    for rec in batch:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
```

Pagination variants: `?page=n` until empty, `next` link in the DOM, cursor in a
JSON response, infinite scroll (Playwright: scroll until height stops growing).
Stop conditions must be explicit — max pages, empty batch, repeated page hash.

### 5. Be a good citizen

- 1 request/second or slower; exponential backoff on 429/5xx.
- Cache raw responses so re-parsing costs nothing.
- Send a real, identifying User-Agent with a contact URL.
- Respect `Retry-After`.
- Do not parallelise a site that did not ask for it.

### 6. Verify before reporting

- Count rows in the file, compare with the site's stated total.
- Spot-check 5 records against the live pages.
- Check null rate per field; a field that is 90% null is a broken selector.
- Dedupe and report both raw and unique counts.

## Escalation ladder

| Symptom | Next step |
|---|---|
| Empty HTML, data appears later | Playwright / `browser_exec` |
| 403 / Cloudflare / bot wall | `blocked-page-recovery` skill |
| Login required | Use the user's existing session; never guess credentials |
| Pagination loops forever | Hash each page; stop on repeat |
| Rate limited | Slow down, add jitter, resume from last id |

## Pitfalls

- A 200 response containing a bot-challenge page parses as "no results".
- CSS classes are hashed build artifacts; prefer semantic attributes, stable
  hrefs, or embedded JSON.
- Lazy-loaded images put the real URL in `data-src`, not `src`.
- Locale-dependent prices: `1.234,56 €` is not `1234.56` without parsing.
- Text nodes include whitespace and non-breaking spaces; normalise before compare.
- Duplicate listings across pages are normal — dedupe by `id`, not by title.
- Scraping personal data has legal limits; aggregate or stop.

## Verify

- [ ] Parser is deterministic on a saved page
- [ ] Total count matches the site (or the gap is explained)
- [ ] 5 spot-checked records match the live page
- [ ] Raw + unique counts reported
- [ ] Raw HTML cached for re-parsing
