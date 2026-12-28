#!/usr/bin/env python3
"""doc_vault.py — tiny encrypted-ish document vault + search + expiry hook.

usage:
  doc_vault.py add FILE --title "..." [--expires YYYY-MM-DD] [--tags a,b]
  doc_vault.py search "query"
  doc_vault.py list

Files are copied into /root/hermes_shared/vault/docs/ with 0600 permissions.
PDF text is extracted with pypdf when available. Expiry is registered in life_vault.
"""
import argparse, pathlib, shutil, sqlite3, sys, time

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DB = SH / "growth" / "docs_vault.db"
VAULT = SH / "vault" / "docs"


def con():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=5)
    c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA busy_timeout=5000")
    c.execute("""CREATE TABLE IF NOT EXISTS docs(id INTEGER PRIMARY KEY, ts INTEGER, title TEXT, path TEXT,
                 expires TEXT DEFAULT '', tags TEXT DEFAULT '', text TEXT DEFAULT '')""")
    return c


def extract(path):
    p = pathlib.Path(path)
    if p.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader
            r = PdfReader(str(p))
            return "\n".join((pg.extract_text() or "") for pg in r.pages[:30])[:20000]
        except Exception:
            return ""
    try:
        return p.read_text(errors="replace")[:20000]
    except Exception:
        return ""


def cmd_add(a):
    src = pathlib.Path(a.file)
    if not src.is_file():
        print("not found:", src); return 1
    VAULT.mkdir(parents=True, exist_ok=True)
    dst = VAULT / f"{int(time.time())}_{src.name}"
    shutil.copyfile(src, dst)
    try:
        dst.chmod(0o600)
    except OSError:
        pass
    text = extract(dst)
    c = con()
    c.execute("INSERT INTO docs(ts,title,path,expires,tags,text) VALUES(?,?,?,?,?,?)",
              (int(time.time()), a.title or src.name, str(dst), a.expires or "", a.tags or "", text))
    c.commit()
    did = c.execute("SELECT last_insert_rowid()").fetchone()[0]
    print(f"doc #{did} saved ({len(text)} chars text)")
    if a.expires:
        try:
            import subprocess
            r = subprocess.run(["python3", str(SH / "bin" / "life_vault.py"), "renewal", a.title or src.name, a.expires],
                               capture_output=True, text=True)
            print("life_vault:", r.stdout.strip() or r.stderr.strip()[:120])
        except Exception as e:
            print("life_vault err", e)
    return 0


def cmd_search(a):
    c = con(); q = a.query
    rows = c.execute("SELECT id,title,expires,tags,substr(text, max(1, instr(lower(text), lower(?)) - 60), 160) FROM docs WHERE lower(title) LIKE ? OR lower(text) LIKE ? OR lower(tags) LIKE ?",
                     (q, f"%{q}%", f"%{q}%", f"%{q}%")).fetchall()
    if not rows:
        print("no match"); return 0
    for r in rows:
        print(f"#{r[0]} {r[1]} exp:{r[2] or '-'} tags:{r[3] or '-'}\n   {r[4][:140]}")
    return 0


def cmd_list(a):
    c = con()
    for r in c.execute("SELECT id,title,expires,tags,path FROM docs ORDER BY id DESC LIMIT 50"):
        print(r)


def main(argv):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("add"); p.add_argument("file"); p.add_argument("--title"); p.add_argument("--expires"); p.add_argument("--tags"); p.set_defaults(fn=cmd_add)
    p = sub.add_parser("search"); p.add_argument("query"); p.set_defaults(fn=cmd_search)
    p = sub.add_parser("list"); p.set_defaults(fn=cmd_list)
    a = ap.parse_args(argv)
    if not getattr(a, "fn", None): ap.print_help(); return 0
    return a.fn(a) or 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
