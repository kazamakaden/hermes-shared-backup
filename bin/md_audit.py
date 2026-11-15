#!/usr/bin/env python3
"""md_audit.py — ตรวจว่าไฟล์ .md ตัวไหนยังถูกใช้ (อ้างจาก script/ทะเบียน) และตัวไหนเก็บเข้ากรุได้
usage: python3 bin/md_audit.py [--root /shared] [--plan out.md] [--apply]
ไม่มี LLM ไม่มีค่าใช้จ่าย: อ่านไฟล์ + grep การอ้างอิง
"""
import argparse, datetime, os, pathlib, re, shutil

ARCHIVE_DIR = "_archive"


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
    ap.add_argument("--plan", default="growth/MD_AUDIT_PLAN_20261115.md")
    ap.add_argument("--apply", action="store_true", help="ย้ายไฟล์ ARCHIVE ไป _archive/<วันที่>/ จริง")
    a = ap.parse_args()

    root = pathlib.Path(a.root)
    md = sorted(p for p in root.glob("*.md") if p.is_file())
    # ไฟล์ที่อาจอ้างถึง: scripts, canon docs, orders, growth
    # ไม่นับ growth/ เป็นแหล่งอ้างอิง (plan/log อ้างชื่อทุกไฟล์ = ทำให้ทุกไฟล์ดู KEEP)
    cand = [p for p in list(root.glob("bin/*")) + list(root.glob("*.md")) + list(root.glob("orders/*.md")) if p.is_file()]

    canon = set()
    for f in ("AGENTS.md", "TEAM_ROSTER.md", "SINGLE_FLOW.md"):
        p = root / f
        if p.exists():
            canon.update(re.findall(r"([A-Za-z0-9_\-]+\.md)", p.read_text(encoding="utf-8", errors="replace")))

    today = datetime.date.today().isoformat()
    rows = []
    for p in md:
        others = [f for f in cand if f != p]
        hits = refs_of(p.name, others)
        txt = p.read_text(encoding="utf-8", errors="replace")[:4000]
        dead_mark = bool(re.search(r"SUPERSEDED|DEPRECATED|ยกเลิก|เลิกใช้", txt))
        mtime = datetime.date.fromtimestamp(p.stat().st_mtime).isoformat()
        if p.name in canon or any(str(h).startswith(str(root / "bin")) for h in hits):
            cls = "KEEP"
        elif hits:
            cls = "KEEP"
        elif dead_mark or mtime < today:
            cls = "ARCHIVE"
        else:
            cls = "REVIEW"
        rows.append({"file": p.name, "kb": round(p.stat().st_size / 1024, 1), "mtime": mtime,
                     "refs": len(hits), "class": cls, "dead_mark": dead_mark})

    plan = root / a.plan
    L = ["# MD AUDIT — ไฟล์ .md ที่ยังใช้ / เก็บเข้ากรุ (15 พ.ย. 2026)", "",
         f"ไฟล์ .md ที่ตรวจ: {len(rows)} · KEEP {sum(1 for r in rows if r['class']=='KEEP')} · "
         f"ARCHIVE {sum(1 for r in rows if r['class']=='ARCHIVE')} · REVIEW {sum(1 for r in rows if r['class']=='REVIEW')}", "",
         "| ไฟล์ | KB | แก้ล่าสุด | อ้างอิง | สถานะ |", "|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['file']} | {r['kb']} | {r['mtime']} | {r['refs']} | {r['class']}{' (superseded)' if r['dead_mark'] else ''} |")
    plan.parent.mkdir(parents=True, exist_ok=True)
    plan.write_text("\n".join(L) + "\n", encoding="utf-8")

    arch = [r["file"] for r in rows if r["class"] == "ARCHIVE"]
    print(f"KEEP {sum(1 for r in rows if r['class']=='KEEP')} · ARCHIVE {len(arch)} · REVIEW {sum(1 for r in rows if r['class']=='REVIEW')}")
    print("ARCHIVE:", ", ".join(arch) or "-")
    print(f"plan -> {plan}")

    if a.apply and arch:
        dest = root / ARCHIVE_DIR / today.replace("-", "")
        dest.mkdir(parents=True, exist_ok=True)
        moved = 0
        for name in arch:
            src = root / name
            if src.exists():
                shutil.move(str(src), str(dest / name))
                moved += 1
        print(f"moved {moved} ไฟล์ -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
