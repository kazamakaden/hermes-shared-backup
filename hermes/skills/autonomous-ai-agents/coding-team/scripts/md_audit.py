#!/usr/bin/env python3
"""md_audit.py — classify root .md files as KEEP / ARCHIVE / REVIEW so unused docs can be retired.
usage: python3 md_audit.py [--root DIR] [--plan PATH] [--apply]
No LLM, no engine: reads files and greps for references. Writes a plan table; --apply moves ARCHIVE to _archive/<date>/.

Copy on the host as bin/md_audit.py. Key detail: growth/ (where the plan is written) is NOT scanned for references,
otherwise the plan's own file listing marks every file KEEP on the second run.
"""
import argparse, datetime, os, pathlib, re, shutil


def refs_of(name, files):
    hits = []
    for f in files:
        try:
            txt = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if name in txt:
            hits.append(str(f))
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared").exists() else "/root/hermes_shared"))
    ap.add_argument("--plan", default="growth/MD_AUDIT_PLAN.md")
    ap.add_argument("--apply", action="store_true", help="move ARCHIVE files to _archive/<date>/")
    a = ap.parse_args()

    root = pathlib.Path(a.root)
    md = sorted(p for p in root.glob("*.md") if p.is_file())
    # growth/ is excluded on purpose: the plan lives there and would reference every file.
    cand = [p for p in list(root.glob("bin/*")) + list(root.glob("*.md")) + list(root.glob("orders/*.md")) if p.is_file()]

    canon = set()
    for f in ("AGENTS.md", "TEAM_ROSTER.md", "SINGLE_FLOW.md"):
        p = root / f
        if p.exists():
            canon.update(re.findall(r"([A-Za-z0-9_\-]+\.md)", p.read_text(encoding="utf-8", errors="replace")))

    today = datetime.date.today().isoformat()
    rows = []
    for p in md:
        hits = refs_of(p.name, [f for f in cand if f != p])
        txt = p.read_text(encoding="utf-8", errors="replace")[:4000]
        dead = bool(re.search(r"SUPERSEDED|DEPRECATED|ยกเลิก|เลิกใช้", txt))
        mtime = datetime.date.fromtimestamp(p.stat().st_mtime).isoformat()
        if p.name in canon or hits:
            cls = "KEEP"
        elif dead or mtime < today:
            cls = "ARCHIVE"
        else:
            cls = "REVIEW"
        rows.append({"file": p.name, "kb": round(p.stat().st_size / 1024, 1), "mtime": mtime,
                     "refs": len(hits), "class": cls, "dead": dead})

    plan = root / a.plan
    L = ["# MD AUDIT — files still in use vs retireable", "",
         f"checked {len(rows)} · KEEP {sum(1 for r in rows if r['class']=='KEEP')} · "
         f"ARCHIVE {sum(1 for r in rows if r['class']=='ARCHIVE')} · REVIEW {sum(1 for r in rows if r['class']=='REVIEW')}", "",
         "| file | KB | mtime | refs | class |", "|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['file']} | {r['kb']} | {r['mtime']} | {r['refs']} | {r['class']}{' (superseded)' if r['dead'] else ''} |")
    plan.parent.mkdir(parents=True, exist_ok=True)
    plan.write_text("\n".join(L) + "\n", encoding="utf-8")

    arch = [r["file"] for r in rows if r["class"] == "ARCHIVE"]
    print(f"KEEP {sum(1 for r in rows if r['class']=='KEEP')} · ARCHIVE {len(arch)} · REVIEW {sum(1 for r in rows if r['class']=='REVIEW')}")
    print("ARCHIVE:", ", ".join(arch) or "-")
    print(f"plan -> {plan}")

    if a.apply and arch:
        dest = root / "_archive" / today.replace("-", "")
        dest.mkdir(parents=True, exist_ok=True)
        moved = 0
        for name in arch:
            src = root / name
            if src.exists():
                shutil.move(str(src), str(dest / name))
                moved += 1
        print(f"moved {moved} -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
