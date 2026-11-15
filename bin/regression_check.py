#!/usr/bin/env python3
"""regression_check.py — จับ "โมเดลแตก" จาก time series ของ daily battery
เทียบ pass rate 7 วันล่าสุด กับ 7 วันก่อนหน้า + ตรวจเคสที่เพิ่งพลาด
usage: regression_check.py [--quiet]
"""
import json, sys, glob, pathlib, datetime, re

BASE = pathlib.Path("/root/hermes_shared")
DAILY = BASE / "bench/daily"
LOG = BASE / "bench/regression.log"
ALERT_DROP = 5.0          # จุดเปอร์เซ็นต์
QUIET = "--quiet" in sys.argv


def load_day(path):
    p = f_ = 0
    tests = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        t = r.get("test") or "parse_duration"
        pa, fa = r.get("passed", 0), r.get("fails", 0)
        p += pa; f_ += fa
        a = tests.setdefault(t, [0, 0]); a[0] += pa; a[1] += fa
    return p, p + f_, tests


days = []
for f in sorted(glob.glob(str(DAILY / "*.jsonl"))):
    m = re.search(r"(\d{4}-\d{2}-\d{2})\.jsonl$", f)
    if not m:
        continue
    d = datetime.date.fromisoformat(m.group(1))
    p, n, tests = load_day(f)
    days.append((d, p, n, tests))

if not days:
    print("no daily data yet — nothing to compare")
    raise SystemExit(0)

days.sort()
today = datetime.date.today()
recent = [x for x in days if (today - x[0]).days <= 7]
prev = [x for x in days if 7 < (today - x[0]).days <= 14]

def rate(rows):
    p = sum(r[1] for r in rows); n = sum(r[2] for r in rows)
    return (p / n * 100) if n else None

r_now, r_prev = rate(recent), rate(prev)
fails_now = {t: v[1] for _, _, _, ts in recent for t, v in ts.items() if v[1] > 0}

alerts = []
if r_prev is not None and r_now is not None and (r_prev - r_now) >= ALERT_DROP:
    alerts.append(f"pass rate ตก {r_prev:.1f}% -> {r_now:.1f}% (≥{ALERT_DROP} จุด)")
if fails_now:
    alerts.append("เคสพลาด: " + ", ".join(f"{t}={c}" for t, c in fails_now.items()))

stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
lines = [f"[{stamp}] recent={r_now if r_now is None else round(r_now,1)}% "
         f"prev={r_prev if r_prev is None else round(r_prev,1)}% days={len(days)} "
         f"alerts={len(alerts)}"]
lines += [f"  ALERT: {a}" for a in alerts]
text = "\n".join(lines)
LOG.parent.mkdir(parents=True, exist_ok=True)
with LOG.open("a", encoding="utf-8") as fh:
    fh.write(text + "\n")
if not QUIET:
    print(text)
raise SystemExit(1 if alerts else 0)
