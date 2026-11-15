#!/usr/bin/env python3
"""repo_local.py — แทน deepwiki MCP: อ่าน README/โครงสร้าง repo จาก GitHub API
usage: python3 bin/repo_local.py owner/repo [คำถาม]
แคช: /root/hermes_shared/kb/repo/<owner>__<repo>.md · เพดาน 80KB ต่อ repo · ไม่ clone (ไม่กินดิสก์)
"""
import json, pathlib, re, subprocess, sys

KB = pathlib.Path("/root/hermes_shared/kb/repo")
KB.mkdir(parents=True, exist_ok=True)
MAX_FILE = 80_000

def api(path):
    r = subprocess.run(["curl", "-sS", "--max-time", "25",
        "https://api.github.com" + path,
        "-H", "Accept: application/vnd.github+json",
        "-H", "User-Agent: hermes-agent"], capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return None

def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    repo = sys.argv[1].strip("/")
    if "/" not in repo:
        print("ต้องเป็น owner/repo"); return 2
    out = KB / (repo.replace("/", "__") + ".md")
    if out.exists() and out.stat().st_size > 500:
        print(out.read_text(encoding="utf-8")[:5000])
        print(f"\n[cache] {out} ({out.stat().st_size} bytes)")
        return 0

    meta = api(f"/repos/{repo}") or {}
    readme = api(f"/repos/{repo}/readme") or {}
    import base64
    body = ""
    if readme.get("content"):
        try:
            body = base64.b64decode(readme["content"]).decode("utf-8", "replace")
        except Exception:
            body = ""
    tree = api(f"/repos/{repo}/contents") or []
    files = [f.get("name") for f in tree if isinstance(f, dict)][:60]

    txt = (f"# {repo}\n"
           f"- description: {meta.get('description')}\n"
           f"- stars: {meta.get('stargazers_count')} · language: {meta.get('language')}\n"
           f"- updated: {meta.get('updated_at')}\n"
           f"- files (root): {', '.join(files)}\n\n## README\n{body[:MAX_FILE // 2]}\n")
    txt = txt[:MAX_FILE]
    out.write_text(txt, encoding="utf-8")
    print(txt[:5000])
    print(f"\n[saved] {out} ({len(txt)} bytes)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
