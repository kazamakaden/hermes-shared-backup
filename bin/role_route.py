#!/usr/bin/env python3
"""role_route.py — ตั้ง engine ตามบทบาท (Kamin 15 พ.ย. 2026)
WRITER  : เขียนเก่งสุดก่อน → gemini → deepseek-v4-pro → deepseek-flash (ไม่ใช้ groq)
CODER   : groq → deepseek-flash → gemini
RESEARCH: gemini → deepseek-flash → groq
REASON  : deepseek-flash (70% ของงานคิด) · ฟรี 30%
เขียน growth/quota/skip.txt ให้ research.py ใช้ (กลไกเดิม)
usage: python3 bin/role_route.py --role writer|coder|research [--explain]
"""
import argparse, pathlib, sys

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
Q = SH / "growth/quota"

# engine chain ที่ research.py รู้จัก: gemini, groq, deepseek
PREF = {
    "writer":   {"skip": ["deepseek"], "model": "gemini-helium", "why": "เขียน: gemini(Helium) → groq (deepseek ออกจากทีม 20 ธ.ค.)"},
    "coder":    {"skip": ["deepseek"], "model": "gemini-helium", "why": "โค้ด: gemini-helium ก่อน → groq (deepseek ออก 20 ธ.ค.)"},
    "research": {"skip": ["deepseek"], "model": "gemini-helium", "why": "วิจัย: gemini-helium → groq"},
    "reason":   {"skip": ["groq", "deepseek"], "model": "gemini-helium", "why": "งานคิด: gemini-helium (ฟรี)"},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--role", required=True, choices=sorted(PREF))
    ap.add_argument("--explain", action="store_true")
    ap.add_argument("--digest", default="", help="ไฟล์ digest ที่จะส่ง — ใช้คำนวณโควตา TPM ของ groq")
    a = ap.parse_args()
    cfg = PREF[a.role]
    Q.mkdir(parents=True, exist_ok=True)
    dead = set()
    f = Q / "dead.txt"
    if f.is_file():
        dead = {ln.split("|")[0].strip() for ln in f.read_text(encoding="utf-8").splitlines() if "|" in ln}
    skip = set(cfg["skip"]) | dead
    # groq org TPM = 8,000 tokens (วัดจริง 15 พ.ย.): prompt ใหญ่กว่านี้จะโดน 413 → ข้ามอัตโนมัติ
    if a.digest and pathlib.Path(a.digest).is_file():
        chars = len(pathlib.Path(a.digest).read_text(encoding="utf-8", errors="replace"))
        tok = int(chars / 3.5)
        if tok > 7000:
            skip.add("groq")
            print(f"(prompt ≈{tok} tokens > 7,000 → ข้าม groq อัตโนมัติ)", file=sys.stderr)
    skip = sorted(skip)
    (Q / "skip.txt").write_text("\n".join(skip) + "\n", encoding="utf-8")
    (Q / "model.txt").write_text(cfg["model"], encoding="utf-8")
    if a.explain:
        print(f"role={a.role}: {cfg['why']}")
        print(f"skip.txt = {skip} · model.txt = {cfg['model']}")
    else:
        print(a.role)
    return 0


if __name__ == "__main__":
    sys.exit(main())
