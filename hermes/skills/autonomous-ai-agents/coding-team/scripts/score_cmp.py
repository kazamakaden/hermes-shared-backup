#!/usr/bin/env python3
"""score_cmp.py — score two answers to the same task on the same source material.
usage: python3 score_cmp.py <answer.md> --digest <source.md> [--min-sections 4]
exit 0 = passes (no fabricated numbers, enough sections, no garbled text)

Deterministic, no LLM: section coverage, numbers absent from the source
(fabrication), URLs that actually appear in the source (real citations), and a
foreign-glyph check. Use it when comparing this team's output against another
model's output so both sides are scored by the same rule instead of by prose.
"""
import argparse
import pathlib
import re
import sys

SECTIONS = {
    "summary": r"(สรุป|summary)",
    "findings": r"(ข้อค้นพบ|findings|key point)",
    "numbers": r"(ตัวเลข|ราคา|number|price)",
    "limits": r"(ข้อจำกัด|ขัดแย้ง|caveat|limitation)",
    "sources": r"(แหล่งอ้างอิง|references?|https?://)",
}


def numbers(text):
    return {t.replace(",", "") for t in re.findall(r"\d+(?:[.,]\d+)*", text)}


def urls(text):
    raw = re.findall(r"https?://[^\s\)\]\>]+", text)
    return {re.sub(r'["\'`,;]+$', "", u).rstrip("/") for u in raw}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("answer")
    ap.add_argument("--digest", required=True)
    ap.add_argument("--min-sections", type=int, default=4)
    a = ap.parse_args()
    ans = pathlib.Path(a.answer).read_text(encoding="utf-8", errors="replace")
    src = pathlib.Path(a.digest).read_text(encoding="utf-8", errors="replace")

    src_nums = numbers(src)
    # ordinals and single/double-digit list markers are not claims
    invented = sorted(n for n in numbers(ans)
                      if n not in src_nums and not (len(n) <= 2 and n.isdigit()))
    cited = urls(ans) & urls(src)
    secs = [k for k, pat in SECTIONS.items() if re.search(pat, ans, re.I)]
    foreign = len(re.findall(r"[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]", ans))

    print(f"chars={len(ans)} lines={ans.count(chr(10)) + 1}")
    print(f"sections={len(secs)}/{len(SECTIONS)} {' '.join(secs) or '-'}")
    print(f"numbers={len(numbers(ans))} invented={len(invented)}"
          + (f" {invented[:8]}" if invented else ""))
    print(f"urls={len(urls(ans))} real={len(cited)}")
    print(f"foreign_glyphs={foreign}")
    ok = not invented and len(secs) >= a.min_sections and foreign < 20
    print("VERDICT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
