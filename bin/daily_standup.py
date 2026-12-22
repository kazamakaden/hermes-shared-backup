#!/usr/bin/env python3
"""Daily standup: queue report + quota status (stdlib only)."""
import argparse, json, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path("/root/hermes_shared/bin")
ICT = timezone(timedelta(hours=7))


def run(args):
    # รันสคริปต์อื่นแบบเงียบ; error = คืน []
    try:
        r = subprocess.run([sys.executable] + args, capture_output=True, text=True, timeout=15)
        if r.returncode != 0:
            return []
        return r.stdout.strip().splitlines()
    except Exception:
        return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    now = datetime.now(timezone.utc).astimezone(ICT)
    lines = [f"**Standup {now:%d/%m %H:%M} ICT**"]
    report = run([str(BASE / "queue.py"), "report"])
    lines += report if report else ["QUEUE ว่าง"]
    quota = run([str(BASE / "quota_guard.py"), "status"])[:2]
    lines += quota
    lines = lines[:10]  # ≤10 บรรทัด
    text = "\n".join(lines)
    if a.json:
        print(json.dumps({"text": text}, ensure_ascii=False))
    else:
        print(text)
    raise SystemExit(0)


if __name__ == "__main__":
    main()
