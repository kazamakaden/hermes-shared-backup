#!/usr/bin/env python3
"""gate_v8.py — gate ชั้น 8 (0 token): กันพูดซ้ำเทียบ 3 ข้อความล่าสุดของ #bot-team + ตรวจที่มาของตัวเลข
usage: gate_v8.py "ข้อความที่จะโพสต์" [--source FILE] [--sim-max 0.55]
exit 0 = ผ่าน · 1 = ไม่ผ่าน (พูดซ้ำเกิน) · [UNVERIFIED] แสดงตัวเลขที่หาไม่เจอใน source"""
import pathlib, re, sys

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
LOG_DIR = SH / "logs" / "bot-team"


def last_msgs(n=3):
    files = sorted(LOG_DIR.glob("*.md"))
    if not files: return []
    txt = files[-1].read_text(errors="replace")
    blocks = re.findall(r"\*\*(?:Luna|Geo|Ami):\*\*(.*?)(?=\n\*\*|\n## |\n---|\Z)", txt, flags=re.S)
    return [b.strip() for b in blocks if b.strip()][-n:]


def ngrams(s, k=5):
    s = re.sub(r"\s+", "", s)
    return {s[i:i + k] for i in range(max(0, len(s) - k + 1))}


def overlap(a, b):
    A, B = ngrams(a), ngrams(b)
    if not A or not B: return 0.0
    return len(A & B) / len(A)


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return 2
    draft = a[0]
    sim_max = float(a[a.index("--sim-max") + 1]) if "--sim-max" in a else 0.55
    src = a[a.index("--source") + 1] if "--source" in a else None
    prev = last_msgs(3)
    sims = [round(overlap(draft, p), 2) for p in prev]
    worst = max(sims) if sims else 0.0
    ok = True
    if worst > sim_max:
        print(f"FAIL similarity {worst:.0%} > {sim_max:.0%} — ต้องเพิ่มหลักฐานใหม่ หรือตอบ [CONSENSUS]")
        ok = False
    else:
        print(f"sim ok (worst {worst:.0%} vs last {len(prev)} msgs)")
    # number provenance
    src_txt = ""
    if src:
        try: src_txt = pathlib.Path(src).read_text(errors="replace")
        except OSError: print("warn: source not readable:", src)
    else:
        for f in [SH / "out" / "CHECK5_REPORT.md", *sorted(SH.glob("*.md")), *sorted(LOG_DIR.glob("*.md"))]:
            try: src_txt += f.read_text(errors="replace")
            except OSError: pass
    nums = re.findall(r"\d[\d,]*(?:\.\d+)?", draft)
    bad = [n for n in dict.fromkeys(nums) if n.rstrip(",") not in src_txt]
    if bad:
        print("[UNVERIFIED] " + ", ".join(bad))
    else:
        print(f"numbers ok ({len(nums)} ตัวอ้างได้)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
