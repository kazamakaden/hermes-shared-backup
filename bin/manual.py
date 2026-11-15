#!/usr/bin/env python3
"""manual.py — รวม "คัมภีร์" ที่ทุก agent ต้องอ่านก่อนทำงาน
order: spec/HOUSE_RULES.md -> spec/<LANG>_STACK.md (ถ้าระบุ/ตรวจได้)
usage:
  python3 bin/manual.py --lang rust            # พิมพ์บริบทพร้อมใช้
  python3 bin/manual.py --guess-from task.md   # เดาภาษาจากคำในงาน
ใช้จากสคริปต์อื่น: from manual import load_manual; text = load_manual("rust")
"""
import argparse, pathlib, re, sys

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
SPEC = SH / "spec"

KEYS = {
    "rust": [r"\brust\b", r"\bcargo\b", r"\baxum\b", r"\bsqlx\b", r"\bborrow"],
    "typescript": [r"\btypescript\b", r"\bts\b", r"\breact\b", r"\btsx\b"],
    "javascript": [r"\bjavascript\b", r"\bnode\b", r"\bexpress\b"],
    "python": [r"\bpython\b", r"\bpy\b", r"\bpytest\b", r"\bfastapi\b"],
    "java": [r"\bjava\b", r"\bspring\b"],
    "sql": [r"\bsql\b", r"\bpostgres\b", r"\bsqlite\b", r"\bquery\b"],
    "php": [r"\bphp\b", r"\blaravel\b"],
    "cpp": [r"\bc\+\+\b", r"\bcpp\b", r"\bcmake\b"],
    "csharp": [r"\bc#\b", r"\bdotnet\b", r"\bcs\b"],
    "golang": [r"\bgo(lang)?\b", r"\bgolang\b"],
}


def guess(text):
    low = text.lower()
    hits = [(sum(1 for p in pats if re.search(p, low)), lang) for lang, pats in KEYS.items()]
    hits.sort(reverse=True)
    return hits[0][1] if hits and hits[0][0] > 0 else ""


def spec_text(lang):
    f = SPEC / f"{lang.upper()}_STACK.md"
    return f.read_text(encoding="utf-8") if f.is_file() else ""


def load_manual(lang="", extra_specs=(), mode="full"):
    """mode=full: HOUSE_RULES + spec ภาษา (งานโค้ด) · mode=minimal: เฉพาะกฎรายงาน (งานเขียน/วิจัย)"""
    parts = []
    house = SPEC / "HOUSE_RULES.md"
    if mode == "minimal" and house.is_file():
        txt = house.read_text(encoding="utf-8")
        i = txt.find("## 6)")
        return txt[i:i + 1200] if i != -1 else ""
    if house.is_file():
        parts.append("=== กฎเหล็กของทีม (ต้องทำตามทุกข้อ) ===\n" + house.read_text(encoding="utf-8"))
    if lang:
        t = spec_text(lang)
        if t:
            parts.append(f"=== มาตรฐานภาษา {lang.upper()} ===\n" + t)
    for s in extra_specs:
        p = pathlib.Path(s)
        if p.is_file():
            parts.append(p.read_text(encoding="utf-8"))
    return "\n\n".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="")
    ap.add_argument("--guess-from", default="")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        for f in sorted(SPEC.glob("*.md")):
            print(f"{f.name:<24}{f.stat().st_size:>7} bytes")
        return 0
    lang = a.lang
    if not lang and a.guess_from and pathlib.Path(a.guess_from).is_file():
        lang = guess(pathlib.Path(a.guess_from).read_text(encoding="utf-8"))
        print(f"[manual] เดาภาษา: {lang or '(ไม่พบ)'}", file=sys.stderr)
    text = load_manual(lang)
    print(text if text else "(ไม่พบคัมภีร์ใน spec/)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
