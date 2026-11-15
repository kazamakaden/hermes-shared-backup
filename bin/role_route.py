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
    "writer":   {"skip": ["groq"], "model": "deepseek-v4-pro", "why": "เขียน: gemini ก่อน → v4-pro → flash (ตัด groq ออก)"},
    "coder":    {"skip": ["gemini"], "model": "deepseek-flash", "why": "โค้ด: groq ก่อน → flash (Gemini กฎซ้อนพลาดบ่อย)"},
    "research": {"skip": [], "model": "deepseek-flash", "why": "วิจัย: gemini → flash → groq"},
    "reason":   {"skip": ["groq"], "model": "deepseek-flash", "why": "งานคิด: deepseek 70% / ฟรี 30%"},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--role", required=True, choices=sorted(PREF))
    ap.add_argument("--explain", action="store_true")
    a = ap.parse_args()
    cfg = PREF[a.role]
    Q.mkdir(parents=True, exist_ok=True)
    dead = set()
    f = Q / "dead.txt"
    if f.is_file():
        dead = {ln.split("|")[0].strip() for ln in f.read_text(encoding="utf-8").splitlines() if "|" in ln}
    skip = sorted(set(cfg["skip"]) | dead)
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
