#!/usr/bin/env python3
"""file_index.py — ค้นหาไฟล์ (FTS5 trigram) จาก Syncthing + เอกสาร · usage:
  file_index.py index          สแกน/อัปเดตดัชนี
  file_index.py search "คำ"   ค้นหา
  file_index.py stats"""
import pathlib, re, sqlite3, sys

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "files.db"
ROOTS = [pathlib.Path("/root/sync/document"), SH / "out", SH / "research"]
EXTS = {".md", ".txt", ".pdf", ".py"}
MAXSIZE = 5 * 1024 * 1024


def conn():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS docs(path TEXT PRIMARY KEY, mtime REAL, size INTEGER)")
    c.execute("CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(path UNINDEXED, text, tokenize='trigram')")
    return c


def extract(p):
    if p.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader
            r = PdfReader(str(p))
            return "\n".join((pg.extract_text() or "") for pg in r.pages[:80])[:200000]
        except Exception:
            return ""
    try:
        return p.read_text(encoding="utf-8", errors="replace")[:200000]
    except Exception:
        return ""


def candidates():
    seen, out = set(), []
    for root in ROOTS:
        if not root.exists(): continue
        for p in root.rglob("*"):
            if ".stfolder" in p.parts or p.name.startswith("."): continue
            if p.is_file() and p.suffix.lower() in EXTS and p.stat().st_size <= MAXSIZE:
                out.append(p)
    for p in SH.glob("*.md"):
        if p.is_file(): out.append(p)
    for p in out:
        if p not in seen:
            seen.add(p); yield p


def do_index():
    c = conn(); n_new = n_up = n_del = 0
    known = {r[0]: (r[1], r[2]) for r in c.execute("SELECT path,mtime,size FROM docs")}
    live = set()
    for p in candidates():
        s = str(p); live.add(s)
        st = p.stat()
        old = known.get(s)
        if old and old[0] == st.st_mtime and old[1] == st.st_size: continue
        txt = extract(p)
        c.execute("INSERT OR REPLACE INTO docs(path,mtime,size) VALUES(?,?,?)", (s, st.st_mtime, st.st_size))
        c.execute("DELETE FROM docs_fts WHERE path=?", (s,))
        c.execute("INSERT INTO docs_fts(path,text) VALUES(?,?)", (s, txt))
        n_new += 0 if old else 1; n_up += 1 if old else 0
    for s in list(known):
        if s not in live:
            c.execute("DELETE FROM docs WHERE path=?", (s,)); c.execute("DELETE FROM docs_fts WHERE path=?", (s,)); n_del += 1
    c.commit()
    c.execute("VACUUM")
    print(f"indexed: new={n_new} updated={n_up} deleted={n_del} total={c.execute('SELECT count(*) FROM docs').fetchone()[0]} "
          f"db={DB.stat().st_size / 1024:.0f}KB")


def do_search(q, n=5):
    c = conn()
    q = q.strip().replace('"', ' ')
    terms = [t for t in re.split(r"\s+", q) if t]
    if not terms: return print("usage: search \"คำ\"")
    parts = []
    for t in terms:
        if len(t) < 3:  # trigram ต้อง ≥3 ตัว — ใช้ LIKE แทน
            parts.append(None)
        else:
            parts.append(f'"{t}"')
    if any(p is None for p in parts):
        like = " AND ".join(["text LIKE ?"] * len(terms))
        rows = c.execute(f"SELECT path, substr(text,1,200) FROM docs_fts WHERE {like} LIMIT ?", (*[f"%{t}%" for t in terms], n)).fetchall()
    else:
        rows = c.execute("SELECT path, snippet(docs_fts,1,'[',']',' … ',10) FROM docs_fts WHERE docs_fts MATCH ? LIMIT ?",
                         (" AND ".join(parts), n)).fetchall()
    print(f"hits {len(rows)}:")
    for p, sn in rows:
        print(f"\n• {p}\n  {sn[:220].replace(chr(10),' ')}" if sn else f"\n• {p}")


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return 0
    if a[0] == "index": do_index()
    elif a[0] == "search": do_search(" ".join(a[1:]))
    elif a[0] == "stats":
        c = conn(); print(c.execute("SELECT count(*) FROM docs").fetchone()[0], "docs in", DB)
    return 0


if __name__ == "__main__":
    sys.exit(main())
