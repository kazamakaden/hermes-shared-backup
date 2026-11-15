#!/usr/bin/env python3
"""weekly_summary.py — สรุป "คุ้มเงินไหม" รายสัปดาห์ (ไม่เรียก LLM, $0)
อ่าน bench/daily/*.jsonl (ผลทดสอบ) + logs/b2b_*.md (ค่าใช้จ่ายจริง) แล้วเขียน ledger
usage: weekly_summary.py [--days 7]
"""
import json, re, sys, glob, pathlib, datetime

BASE = pathlib.Path("/root/hermes_shared")
DAYS = 7
if "--days" in sys.argv:
    DAYS = int(sys.argv[sys.argv.index("--days") + 1])
today = datetime.date.today()
start = today - datetime.timedelta(days=DAYS - 1)

rows = []
for f in glob.glob(str(BASE / "bench/daily/*.jsonl")):
    for line in open(f, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            pass

runs = len(rows)
checks = sum(r.get("passed", 0) + r.get("fails", 0) for r in rows)
passed = sum(r.get("passed", 0) for r in rows)
test_cost = sum(float(r.get("est_cost_usd") or 0) for r in rows)
by_test = {}
for r in rows:
    t = r.get("test") or "parse_duration"
    a = by_test.setdefault(t, [0, 0])
    a[0] += r.get("passed", 0); a[1] += r.get("fails", 0)

b2b_cost = 0.0
b2b_runs = 0
for f in glob.glob(str(BASE / "logs/b2b_*.md")):
    try:
        st = pathlib.Path(f).stat()
        if datetime.date.fromtimestamp(st.st_mtime) < start:
            continue
        txt = open(f, encoding="utf-8", errors="replace").read()
        m = re.search(r"cost ประมาณ: \$([0-9.]+)", txt)
        if m:
            b2b_cost += float(m.group(1)); b2b_runs += 1
    except OSError:
        pass

total_cost = test_cost + b2b_cost
rate = (passed / checks * 100) if checks else 0.0
per_check = (total_cost / checks) if checks else 0.0

out = BASE / "bench/weekly"; out.mkdir(parents=True, exist_ok=True)
md = [f"# สรุปสัปดาห์ {start} → {today}", ""]
md.append(f"- รอบทดสอบ: **{runs}** (b2b {b2b_runs} ครั้ง)")
md.append(f"- เคสที่ตรวจ: **{checks}** · ผ่าน **{passed}** ({rate:.1f}%) · พลาด **{checks-passed}**")
md.append(f"- ค่าใช้จ่าย: **${total_cost:.4f}** (ทดสอบ ${test_cost:.4f} + L7 ${b2b_cost:.4f})")
md.append(f"- ต้นทุนต่อเคส: **${per_check:.6f}**")
md.append("")
md.append("| ชุดทดสอบ | ผ่าน | พลาด |")
md.append("|---|---|---|")
for t, (p, f_) in sorted(by_test.items()):
    md.append(f"| {t} | {p} | {f_} |")
md.append("")
verdict = "ผ่าน" if (rate >= 95 and total_cost <= 2 * DAYS / 7) else "ต้องตรวจ"
md.append(f"**สถานะ: {verdict}** (เกณฑ์: ผ่าน ≥95% และ ≤$2/เดือน)")
text = "\n".join(md)
(out / f"{today.isoformat()}.md").write_text(text, encoding="utf-8")
with (out / "ledger.md").open("a", encoding="utf-8") as fh:
    fh.write(text + "\n\n---\n\n")
print(text)
