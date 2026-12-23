#!/usr/bin/env python3
"""radar.py — weekly opportunity radar (hackathon / internship / freelance / jobs) via Brave Search.

usage: radar.py run [--dry] [--queries "q1|q2"] [--n 3]
Writes growth/radar.db; top hits sent through notify_router (P2 digest).
"""
import argparse, json, os, pathlib, sqlite3, sys, time, urllib.parse
_d = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if p and os.path.realpath(p) != os.path.realpath(_d)]

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "radar.db"
ENVF = pathlib.Path("/root/.hermes/.env")
QUERIES = [
    "hackathon Thailand 2026 รับสมัคร",
    "internship AI machine learning Bangkok 2026",
    "freelance Python AI agent remote",
    "AI engineer job Bangkok 2026",
]
KW_OPP = ["hackathon", "internship", "freelance", "hiring", "รับสมัคร", "แข่งขัน", "scholarship"]
KW_STACK = ["python", "ai", "agent", "linux", "docker", "llm", "data", "machine learning"]


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="):
                v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return v or d


def con():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=5)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("""CREATE TABLE IF NOT EXISTS hits(id INTEGER PRIMARY KEY, ts INTEGER, title TEXT, url TEXT UNIQUE,
                 desc TEXT, score INTEGER, query TEXT, sent INTEGER DEFAULT 0)""")
    return c


def score(title, desc):
    t = (title + " " + desc).lower()
    s = sum(2 for k in KW_OPP if k in t) + sum(1 for k in KW_STACK if k in t)
    return min(s, 10)


def run(queries, n, dry=False):
    key = env("BRAVE_API_KEY")
    if not key:
        print("no BRAVE_API_KEY"); return 1
    import requests
    c = con(); added = 0
    for q in queries:
        try:
            r = requests.get("https://api.search.brave.com/res/v1/web/search",
                             params={"q": q, "count": 8},
                             headers={"X-Subscription-Token": key, "Accept": "application/json"}, timeout=25)
            data = r.json()
        except Exception as e:
            print("err", q, e); continue
        for it in (data.get("web", {}).get("results") or []):
            url = it.get("url") or ""
            title = it.get("title") or ""
            desc = it.get("description") or ""
            if not url: continue
            sc = score(title, desc)
            cur = c.execute("INSERT OR IGNORE INTO hits(ts,title,url,desc,score,query) VALUES(?,?,?,?,?,?)",
                            (int(time.time()), title[:200], url, desc[:400], sc, q))
            added += cur.rowcount
    c.commit()
    rows = c.execute("SELECT id,title,url,score,query FROM hits ORDER BY id DESC LIMIT 20").fetchall()
    rows.sort(key=lambda x: -x[3])
    top = rows[:n]
    for r in top:
        print(f"[{r[3]}/10] {r[1]} — {r[2]}")
    if not top:
        print("no hits"); return 0
    msg = "📡 radar top:\n" + "\n".join(f"• [{r[3]}/10] {r[1]} — {r[2]}" for r in top)
    if not dry:
        sys.path.insert(0, str(SH / "bin"))
        try:
            import notify_router
            notify_router.send("P2", "radar", msg)
            c.executemany("UPDATE hits SET sent=1 WHERE id=?", [(r[0],) for r in top]); c.commit()
        except Exception as e:
            print("router err", e)
    print("added", added, "hits")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("run"); p.add_argument("--dry", action="store_true"); p.add_argument("--queries"); p.add_argument("--n", type=int, default=3)
    p2 = sub.add_parser("list"); p2.add_argument("--n", type=int, default=10)
    a = ap.parse_args(argv)
    if a.cmd == "run":
        qs = a.queries.split("|") if a.queries else QUERIES
        return run(qs, a.n, a.dry)
    if a.cmd == "list":
        c = con()
        for r in c.execute("SELECT ts,score,title,url FROM hits ORDER BY score DESC, id DESC LIMIT ?", (a.n,)):
            print(r)
        return 0
    ap.print_help(); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
