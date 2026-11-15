#!/usr/bin/env python3
"""docs_local.py — แทน context7 MCP: ค้นเอกสารไลบรารีแล้วแคชไว้ในเครื่อง
usage: python3 bin/docs_local.py "<library> <คำถาม>"
แคช: /root/hermes_shared/kb/docs/<slug>.md · เพดาน 60KB ต่อไฟล์ · รวม ≤ 5MB
"""
import json, pathlib, re, subprocess, sys

KB = pathlib.Path("/root/hermes_shared/kb/docs")
KB.mkdir(parents=True, exist_ok=True)
MAX_FILE = 60_000
MAX_TOTAL = 5_000_000

def env(k):
    p = pathlib.Path("/root/.hermes/.env")
    if not p.exists():
        return ""
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""

def prune():
    files = sorted(KB.glob("*.md"), key=lambda f: f.stat().st_mtime)
    total = sum(f.stat().st_size for f in files)
    while total > MAX_TOTAL and files:
        f = files.pop(0)
        total -= f.stat().st_size
        f.unlink(missing_ok=True)

def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    q = " ".join(sys.argv[1:])
    slug = re.sub(r"[^a-z0-9]+", "-", q.lower())[:60].strip("-")
    out = KB / f"{slug}.md"
    if out.exists() and out.stat().st_size > 500:
        print(out.read_text(encoding="utf-8")[:4000])
        print(f"\n[cache] {out} ({out.stat().st_size} bytes)")
        return 0

    key = env("BRAVE_API_KEY")
    hits = []
    r = subprocess.run(["curl", "-sS", "--max-time", "25",
        "https://api.search.brave.com/res/v1/web/search?q=" + q.replace(" ", "%20") + "&count=5",
        "-H", "X-Subscription-Token: " + key, "-H", "Accept: application/json"],
        capture_output=True, text=True)
    try:
        for it in json.loads(r.stdout).get("web", {}).get("results", [])[:5]:
            hits.append((it.get("url"), (it.get("description") or "").strip()))
    except Exception:
        pass
    if not hits:
        print("ไม่พบผลค้นหา"); return 1

    lines = [f"# {q}\n"]
    for url, desc in hits:
        lines.append(f"## {url}\n{desc}\n")
    txt = "\n".join(lines)[:MAX_FILE]
    out.write_text(txt, encoding="utf-8")
    prune()
    print(txt[:4000])
    print(f"\n[saved] {out} ({len(txt)} bytes)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
