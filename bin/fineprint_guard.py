#!/usr/bin/env python3
"""fineprint_guard.py — deterministic scam-link check + contract fine-print keywords.

usage:
  fineprint_guard.py url https://...
  fineprint_guard.py text "ข้อความสัญญา..."
"""
import argparse, json, re, subprocess, sys, urllib.parse

SHORTENERS = {"bit.ly", "t.co", "tinyurl.com", "goo.gl", "is.gd", "cutt.ly", "shorturl.at", "rebrand.ly", "s.id", "lin.ee"}
RISK_WORDS = [
    ("auto-renew", "ต่ออายุอัตโนมัติ"), ("automatically renew", "ต่ออายุอัตโนมัติ"), ("auto renew", "ต่ออายุอัตโนมัติ"),
    ("non-refundable", "ไม่คืนเงิน"), ("no refund", "ไม่คืนเงิน"), ("penalty", "ค่าปรับ"), ("late fee", "ค่าปรับ"),
    ("indemnif", "ชดใช้ค่าเสียหาย"), ("arbitration", "อนุญาโตตุลาการ"), ("liability", "ความรับผิด"),
    ("terminate", "บอกเลิกสัญญา"), ("ต้องแจ้งล่วงหน้า", "เงื่อนไขแจ้งล่วงหน้า"), ("ไม่คืนเงิน", "ไม่คืนเงิน"),
    ("งดเว้น", "ข้อจำกัดความรับผิด"),
]


def check_url(u):
    flags = []
    p = urllib.parse.urlparse(u)
    host = (p.hostname or "").lower()
    if p.scheme != "https": flags.append("not https")
    try:
        import ipaddress
        ipaddress.ip_address(host); flags.append("raw IP host")
    except ValueError:
        pass
    if "@" in (p.netloc or ""): flags.append("@ in URL")
    if host in SHORTENERS: flags.append("shortener")
    if "xn--" in host: flags.append("punycode")
    if host.count(".") >= 4: flags.append("many subdomains")
    if len(host) > 40: flags.append("long host")
    age_days = None
    dom = ".".join(host.split(".")[-2:]) if host else ""
    if dom:
        r = subprocess.run(["curl", "-sS", "-m", "15", "-H", "Accept: application/rdap+json", "https://rdap.org/domain/" + dom],
                           capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
            for ev in d.get("events", []):
                if ev.get("eventAction") == "registration":
                    from datetime import datetime, timezone
                    t = datetime.fromisoformat(ev["eventDate"].replace("Z", "+00:00"))
                    age_days = int((datetime.now(timezone.utc) - t).days)
        except Exception:
            pass
    if age_days is not None and age_days < 180:
        flags.append(f"domain age {age_days}d (<180)")
    print(f"url: {u}\ndomain: {dom} · age: {age_days if age_days is not None else '?'}d")
    print("RISK:", "; ".join(flags) if flags else "no obvious red flags")
    return len(flags)


def check_text(t):
    low = t.lower(); hits = []
    for w, label in RISK_WORDS:
        if w.lower() in low:
            hits.append(f"{w} ({label})")
    print("fine-print hits:", len(hits))
    for h in hits: print(" -", h)
    return len(hits)


def main(argv):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("url"); p.add_argument("url"); p.set_defaults(fn=lambda a: check_url(a.url) and 0)
    p = sub.add_parser("text"); p.add_argument("text"); p.set_defaults(fn=lambda a: check_text(a.text) and 0)
    a = ap.parse_args(argv)
    if not getattr(a, "fn", None): ap.print_help(); return 0
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
