#!/usr/bin/env python3
"""credential_export_audit.py — audit a password-manager export without printing secrets.

    python3 credential_export_audit.py export.csv [--top 5]

Reads name,url,username,password,note (Google Password Manager / Chrome / Bitwarden CSV shape),
prints counts, reuse families (by shared number substring), length bands, and a money-service
table showing user / length / reuse|weak|ok. Never prints a password value.

Exit 0 always: the artefact is the report, not a pass/fail.
"""
import argparse
import collections
import csv
import re
import sys

MONEY = ("bank", "broker", "settrade", "fnsyrus", "forex", "xm.com", "exness", "gmi-ma",
         "iqoption", "bitkub", "crypto", "paypal", "shopee", "amazon", "lazada", "loan",
         "cloudflare", "oracle", "supabase", "aws", "azure", "googleapis")
NUM = re.compile(r"\d{6,}")


def load(path):
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        return [r for r in csv.DictReader(fh)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--top", type=int, default=5)
    a = ap.parse_args()
    rows = load(a.path)
    pw = [r.get("password") or "" for r in rows]
    withpw = [p for p in pw if p]
    counts = collections.Counter(withpw)
    print(f"rows={len(rows)} with_password={len(withpw)} unique={len(set(withpw))}")
    top = counts.most_common(a.top)
    print(f"top{a.top}_cover={sum(n for _, n in top)} accounts")
    print(f"under_10_chars={sum(1 for p in withpw if len(p) < 10)} all_digits={sum(1 for p in withpw if p.isdigit())}")

    fams = collections.Counter()
    for p in withpw:
        m = NUM.search(p)
        fams[m.group(0) if m else "<no long number>"] += 1
    print("families:", ", ".join(f"{k}={v}" for k, v in fams.most_common(6)))

    print("\n| service | user | len | status |")
    print("|---|---|---|---|")
    for r in rows:
        blob = (r.get("name") or "") + " " + (r.get("url") or "")
        if not any(k in blob.lower() for k in MONEY):
            continue
        p = r.get("password") or ""
        status = "reuse" if counts[p] > 1 else ("weak" if len(p) < 12 else "ok")
        name = (r.get("name") or r.get("url") or "?")[:34]
        user = (r.get("username") or "")[:30]
        print(f"| {name} | {user} | {len(p)} | {status} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
