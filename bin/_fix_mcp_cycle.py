#!/usr/bin/env python3
"""_fix_mcp_cycle.py — ใช้ Brave Search API (curl) แทน hermes_tools เพื่อให้รันบน host ได้จริง"""
import pathlib, ast

p = pathlib.Path("/root/hermes_shared/bin/mcp_skill_cycle.py")
t = p.read_text(encoding="utf-8")
start = t.index("    # ค้นเว็บผ่าน hermes CLI ถ้ามี")
end = t.index("    if not bullets:")
new = '''    # ค้นเว็บผ่าน Brave Search API (ฟรี ใช้คีย์ใน .env) — ไม่ใช้ LLM ไม่เปลืองโทเคน
    bullets, urls = [], []
    key = ""
    for line in pathlib.Path("/root/.hermes/.env").read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("BRAVE_API_KEY="):
            key = line.split("=", 1)[1].strip().strip('"').strip("'")
    for q in queries:
        try:
            qq = q.replace(" ", "%20")
            r = subprocess.run(["curl", "-sS", "--max-time", "25",
                f"https://api.search.brave.com/res/v1/web/search?q={qq}&count=3",
                "-H", "X-Subscription-Token: " + key, "-H", "Accept: application/json"],
                capture_output=True, text=True)
            d = json.loads(r.stdout)
            for it in (d.get("web", {}) or {}).get("results", [])[:2]:
                u = it.get("url"); desc = (it.get("description") or "").strip()
                if u and u not in urls:
                    urls.append(u)
                if desc:
                    bullets.append(re.sub(r"\\s+", " ", desc)[:180])
        except Exception as e:
            bullets.append(f"(brave error: {type(e).__name__})")

'''
t = t[:start] + new + t[end:]
p.write_text(t, encoding="utf-8")
ast.parse(t)
print("patched to Brave API:", "api.search.brave.com" in t)
