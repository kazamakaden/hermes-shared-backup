#!/usr/bin/env python3
"""Remove public /agentka/ static-site routes from nginx (site moved to GitHub Pages)."""
import re, pathlib, shutil, sys

P = pathlib.Path("/etc/nginx/sites-enabled/00-hermes-line-preview.conf")
s = P.read_text()
orig = s
lines = s.splitlines(True)
out, skip = [], False
removed = []
i = 0
while i < len(lines):
    l = lines[i]
    if ("location = /llms.txt" in l or "location = /robots.txt" in l
            or "location = /sitemap.xml" in l or "location = /agentka " in l):
        removed.append(l.strip()); i += 1; continue
    if l.strip().startswith("location /agentka/"):
        removed.append("location /agentka/ { ... }")
        # skip block until closing brace line
        while i < len(lines) and lines[i].strip() != "}":
            i += 1
        i += 1
        continue
    out.append(l); i += 1
new = "".join(out)
if new != orig:
    shutil.copyfile(str(P), str(P) + ".bak-agentka")
    P.write_text(new)
    print("REMOVED:", removed)
else:
    print("nothing to remove (already clean)")
