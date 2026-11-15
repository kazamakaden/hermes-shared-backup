#!/usr/bin/env python3
"""check_manual.py — ตรวจโค้ดที่ AI เขียนว่าผิด HOUSE_RULES ข้อไหน (ตรวจด้วย regex ไม่ต้องรัน)
usage: python3 bin/check_manual.py <file> [<file> ...]
exit 0 = ไม่พบการละเมิด, 1 = พบ
"""
import pathlib, re, sys

RULES = [
    ("2.1 unwrap/expect (Rust, ทางรับ input)", r"\.(unwrap|expect)\(", r"\.rs$"),
    ("2.2 any ใน TypeScript", r":\s*any\b|<any>|as any", r"\.(ts|tsx)$"),
    ("2.3 SQL ต่อสตริง / ORM", r"query\(\s*&\s*format!|execute\(\s*&\s*format!|SELECT .*\+\s*(req|input|param)", r"\.rs$"),
    ("2.3 ORM", r"(Diesel|SeaORM|prisma|sequelize|typeorm|Eloquent)", r"\.(rs|ts|js|php)$"),
    ("2.4 console.log/print ค้าง", r"\bconsole\.log\(|^\s*print\(", r"\.(ts|tsx|js|py)$"),
    ("2.5 unsafe / eval / innerHTML", r"\bunsafe\s*\{|\beval\(|innerHTML\s*=", r"\.(rs|ts|tsx|js)$"),
]
SKIP_DIRS = {"target", "node_modules", ".git", "dist", "build"}


def scan(p):
    hits = []
    text = p.read_text(encoding="utf-8", errors="replace")
    test_at = text.find("#[cfg(test)]")     # โค้ดเทสต์ได้รับยกเว้น (ไม่ใช่เส้นทางรับ input ผู้ใช้)
    for name, pat, extpat in RULES:
        if not re.search(extpat, p.name):
            continue
        for m in re.finditer(pat, text, re.M):
            if test_at != -1 and m.start() > test_at and p.suffix == ".rs":
                continue
            line = text[: m.start()].count("\n") + 1
            hits.append((name, p.name, line, text.splitlines()[line - 1].strip()[:100]))
    return hits


def main():
    files = []
    for arg in sys.argv[1:]:
        p = pathlib.Path(arg)
        if p.is_dir():
            files += [f for f in p.rglob("*") if f.is_file() and not (set(f.parts) & SKIP_DIRS)]
        elif p.is_file():
            files.append(p)
    if not files:
        print("usage: check_manual.py <file|dir> [...]")
        return 2
    allhits = []
    for f in files:
        if f.suffix in {".rs", ".ts", ".tsx", ".js", ".py", ".php"}:
            allhits += scan(f)
    if not allhits:
        print(f"PASS: ตรวจ {len(files)} ไฟล์ ไม่พบการละเมิด HOUSE_RULES")
        return 0
    for name, fn, ln, src in allhits[:40]:
        print(f"VIOLATION [{name}] {fn}:{ln}  {src}")
    print(f"FAIL: {len(allhits)} จุดใน {len({h[1] for h in allhits})} ไฟล์")
    return 1


if __name__ == "__main__":
    sys.exit(main())
