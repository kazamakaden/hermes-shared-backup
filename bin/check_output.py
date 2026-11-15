#!/usr/bin/env python3
import argparse
import re
import sys

FOREIGN = re.compile(
    "[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
    "\u1100-\u11ff\u3130-\u318f\uac00-\ud7af"
    "\u3040-\u30ff\u31f0-\u31ff"
    "\u0600-\u06ff\u0750-\u077f\u0590-\u05ff\u0530-\u058f"
    "\u0400-\u04ff\u0500-\u052f"
    "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]"
)

COMPARE = re.compile(r"ที่สุด|ดีกว่า|เร็วขึ้น|การันตี|100\s*[%％]|คุ้มค่า")
FAKE = re.compile(r"ผมเคย|ฉันเคย|ลูกค้าของเรา|หลายคนบอก")
NUMBER = re.compile(r"(?<![\d.])\d+(?:[.,]\d+)*(?![\d.])")

class Parser(argparse.ArgumentParser):
    def error(self, message):
        print("FAIL: %s" % message)
        print("FAIL")
        raise SystemExit(1)

def canon(token):
    token = token.replace(",", "")
    if "." in token:
        token = token.rstrip("0").rstrip(".")
    return token or "0"

def allowed_numbers(values):
    allowed = set()
    raw = " ".join(values)
    for token in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", raw):
        allowed.add(canon(token))
    return allowed

def read_text(parser, args):
    parts = []
    if args.file is not None:
        try:
            handle = sys.stdin if args.file == "-" else open(
                args.file, encoding="utf-8", errors="replace")
            with handle:
                parts.append(handle.read())
        except OSError as exc:
            parser.error("cannot read %s: %s" % (args.file, exc))
    parts.extend(args.text)
    if not parts:
        if sys.stdin.isatty():
            parser.error("no text (use TEXT, --file PATH, or stdin)")
        parts.append(sys.stdin.read())
    return "\n".join(parts)

def main():
    parser = Parser(description="Check output before delivery")
    parser.add_argument("--nums", action="append", default=[],
                        metavar="LIST", help="allowed numbers, comma-separated")
    parser.add_argument("--file", metavar="PATH",
                        help="read text from PATH ('-' for stdin)")
    parser.add_argument("text", nargs="*", help="text to check")
    args = parser.parse_args()

    text = read_text(parser, args)
    if not text.strip():
        print("FAIL: no text")
        print("FAIL")
        return 1

    issues = []
    foreign = FOREIGN.search(text)
    if foreign:
        issues.append("foreign characters: %r" % foreign.group())
    compare = COMPARE.search(text)
    if compare:
        issues.append("comparative claim: %r" % compare.group())
    fake = FAKE.search(text)
    if fake:
        issues.append("fake testimonial: %r" % fake.group())

    allowed = allowed_numbers(args.nums)
    for token in NUMBER.findall(text):
        if token.count(".") >= 2:      # version-like (2.1.145) ไม่ใช่ตัวเลขข้อมูล
            continue
        if canon(token) not in allowed:
            issues.append("number not allowed: %s" % token)

    issues = list(dict.fromkeys(issues))
    for issue in issues:
        print("FAIL: %s" % issue)
    print("FAIL" if issues else "PASS")
    return 1 if issues else 0

if __name__ == "__main__":
    sys.exit(main())
