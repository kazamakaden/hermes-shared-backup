#!/usr/bin/env python3
"""Fetch URLs with curl and write tag-stripped text per page.

Fallback for when web_extract is rate-limited (HTTP 429), 404s a live URL, or
returns a truncated page. The stripped text keeps table cells (joined with ' | ')
and line structure, which is enough to grep survey percentages and spec prose.

Usage:
    python fetch_text.py URL [URL ...] [-o OUTDIR]
Prints: "<chars> <path> <url>" per page; 0 chars means the fetch failed.
"""

import argparse
import html
import os
import re
import subprocess
import sys

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"


def strip_html(raw: str) -> str:
    t = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", raw)
    t = re.sub(r"(?is)<br\s*/?>", "\n", t)
    t = re.sub(r"(?is)</(p|div|li|tr|h[1-6]|table|section|article|dd|dt)>", "\n", t)
    t = re.sub(r"(?is)</t[dh]>", " | ", t)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t\xa0]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t.strip()


def fetch(url: str, outdir: str) -> tuple[int, str]:
    try:
        r = subprocess.run(
            ["curl", "-sSL", "--compressed", "-m", "40", "-A", UA, url],
            capture_output=True, text=True, errors="ignore",
        )
        raw = r.stdout or ""
    except OSError as exc:  # curl missing is a setup problem, report it plainly
        print(f"curl unavailable: {exc}", file=sys.stderr)
        return 0, ""
    text = strip_html(raw) if raw else ""
    slug = re.sub(r"[^A-Za-z0-9]+", "_", url)[:90]
    path = os.path.join(outdir, slug + ".txt")
    if text:
        os.makedirs(outdir, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    return len(text), path


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("urls", nargs="+")
    ap.add_argument("-o", "--outdir", default="pages_txt")
    args = ap.parse_args(argv)
    failed = 0
    for url in args.urls:
        n, path = fetch(url, args.outdir)
        print(n, path or "-", url)
        if not n:
            failed += 1
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
