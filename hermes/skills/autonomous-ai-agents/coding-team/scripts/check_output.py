#!/usr/bin/env python3
"""check_output.py — delivery gate for Thai copy / reports / posts before they ship.

Flags four failure modes that recur in this team's output:
  1. foreign-script characters (CJK / Hangul / Cyrillic / Polish) inside Thai text
  2. comparative superlatives with nothing behind them
  3. fabricated testimonials ("I used to sit in the same office as you")
  4. numbers that are not in the caller-supplied whitelist

Last line is PASS or FAIL; exit code 0 = PASS, 1 = FAIL.

Usage:
  python3 check_output.py "คอร์สนี้มีวิดีโอ 20 บท ราคา 1,990 บาท" --nums 20,1,990
  python3 check_output.py --file draft.md --nums 1990

Portable copy — the live install is /root/hermes_shared/bin/check_output.py.
"""
import argparse
import pathlib
import re
import sys

FOREIGN = re.compile(
    "[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
    "\u3040-\u30ff\uac00-\ud7af"
    "\u0400-\u04ff\u0500-\u052f"
    "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]"
)
COMPARE = re.compile(r"ที่สุด|ดีกว่า|เร็วขึ้น|การันตี|100\s*[%％]|คุ้มค่า|คุ้มที่สุด")
FAKE = re.compile(r"ผมเคย|ฉันเคย|ลูกค้าของเรา|หลายคนบอก|เรื่องจริงของ")
NUMBER = re.compile(r"(?<![\d.])\d+(?:[.,]\d+)*(?![\d.])")


def canon(token: str) -> str:
    """1,990 / 1990.0 / 1 990 -> 1990 so the whitelist matches what humans write."""
    token = token.replace(",", "").replace(" ", "")
    if "." in token:
        token = token.rstrip("0").rstrip(".")
    return token or "0"


def allowed_numbers(values):
    """Split on thousands groups, not on every comma: '20,1,990' -> {'20','1990'}.

    Splitting naively on comma turns 1,990 into 1 and 990 and makes clean copy fail.
    """
    allowed = set()
    raw = " ".join(values)
    for token in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", raw):
        allowed.add(canon(token))
    return allowed


def main() -> int:
    ap = argparse.ArgumentParser(description="Gate copy before delivery")
    ap.add_argument("text", nargs="*", help="text to check")
    ap.add_argument("--file", help="read the text from a file instead")
    ap.add_argument("--nums", action="append", default=[], metavar="LIST",
                    help="numbers allowed to appear (comma or space separated, repeatable)")
    args = ap.parse_args()

    text = " ".join(args.text)
    if args.file:
        text = pathlib.Path(args.file).read_text(encoding="utf-8") + " " + text
    if not text.strip():
        print("FAIL: no text")
        print("FAIL")
        return 1

    issues = []
    for match in FOREIGN.finditer(text):
        issues.append("foreign characters: %r" % match.group())
        break
    for match in COMPARE.finditer(text):
        issues.append("comparative claim: %r" % match.group())
    for match in FAKE.finditer(text):
        issues.append("fake testimonial: %r" % match.group())

    allowed = allowed_numbers(args.nums)
    for token in NUMBER.findall(text):
        if canon(token) not in allowed:
            issues.append("number not allowed: %s" % token)

    seen, ordered = set(), []
    for issue in issues:
        if issue not in seen:
            seen.add(issue)
            ordered.append(issue)
    for issue in ordered:
        print("FAIL: %s" % issue)
    print("FAIL" if ordered else "PASS")
    return 1 if ordered else 0


if __name__ == "__main__":
    sys.exit(main())
