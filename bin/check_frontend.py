#!/usr/bin/env python3
"""check_frontend.py — บังคับใช้ guides/FRONTEND_* กับไฟล์ HTML (ไม่ใช้ dependency ภายนอก)
ตรวจ 7 ข้อ: hover ครบ · focus-visible · active · reduce-motion (ห้าม transition:none) · ระยะเวลา ms อยู่ในช่วง
· ไม่มี autoplay/carousel/parallax · ไอคอนล้วนต้องมี aria-label
usage: python3 bin/check_frontend.py <file.html> [--min-hover 2]
exit 0 = ผ่าน · 1 = พบข้อบกพร่อง (พิมพ์บรรทัด/สาเหตุให้แก้)
"""
import argparse, pathlib, re, sys

MAX_MS = 400          # งาน UI ต้องไม่เกิน 400ms (hallmark reference)
ALLOWED = {100, 150, 200, 250, 300, 400}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--min-hover", type=int, default=2)
    a = ap.parse_args()
    p = pathlib.Path(a.file)
    if not p.is_file():
        print(f"FAIL: ไม่พบไฟล์ {p}")
        return 1
    html = p.read_text(encoding="utf-8", errors="replace")
    css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S))
    bad = []

    if css.count(":hover") < a.min_hover:
        bad.append(f"hover มี {css.count(':hover')} จุด (ต้อง ≥{a.min_hover})")
    if ":focus-visible" not in css:
        bad.append("ไม่มี :focus-visible (คีย์บอร์ดใช้ไม่ได้)")
    if ":active" not in css:
        bad.append("ไม่มี :active (ไม่มีการตอบสนองตอนกด)")
    if "prefers-reduced-motion" not in css:
        bad.append("ไม่มีบล็อก prefers-reduced-motion")
    elif re.search(r"transition\s*:\s*none", css):
        bad.append("reduce-motion ใช้ transition:none (transitionend ไม่เกิด) — ใช้ opacity แทน")

    parsed = []
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(ms|s)\b", css):
        v, unit = float(m.group(1)), m.group(2)
        parsed.append(round(v * 1000) if unit == "s" else round(v))
    slow = sorted({d for d in parsed if d > MAX_MS})
    if slow:
        bad.append(f"ระยะเวลาเกิน {MAX_MS}ms: {slow} (งาน UI ใช้ 100–300ms)")

    for word in ("carousel", "autoplay", "parallax"):
        if word in html.lower():
            bad.append(f"พบ '{word}' (ห้ามตามคู่มือ)")

    icons = len(re.findall(r"<svg\b", html))
    labels = len(re.findall(r"aria-label=", html))
    if icons and labels == 0:
        bad.append(f"มีไอคอน {icons} ตัวแต่ไม่มี aria-label เลย")

    if not re.search(r"@media[^{]*max-width", css):
        bad.append("ไม่มี @media (max-width…) — มือถือจะแตก (ต้องมี breakpoint)")
    inline = len(re.findall(r'\sstyle="', html))
    if inline > 3:
        bad.append(f"inline style {inline} จุด (เกิน 3) — ย้ายเข้า CSS class")

    if not re.search(r"<h1\b", html):
        bad.append("ไม่มี <h1>")
    if "lang=" not in html:
        bad.append("ไม่มี lang บน <html>")

    print(f"{p.name}: {len(html.splitlines())} บรรทัด · hover {css.count(':hover')} · icons {icons} · labels {labels}")
    for b in bad:
        print("  FAIL", b)
    print("FRONTEND: " + ("PASS" if not bad else f"FAIL {len(bad)} ข้อ"))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
