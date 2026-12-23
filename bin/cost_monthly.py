#!/usr/bin/env python3
"""cost_monthly.py — สรุปรายเดือน: token, USD, THB ของ Hermes + VPS -> Discord
usage: cost_monthly.py [--dry] [--file] [--month YYYY-MM]
อ่าน: /root/.hermes/state.db (session_model_usage) + growth/cost.db + fx (open.er-api.com)
"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import json, pathlib, sqlite3
from datetime import datetime, timezone, timedelta

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
ENVF = pathlib.Path("/root/.hermes/.env")
STATE = pathlib.Path("/root/.hermes/state.db")
CH = os.environ.get("COST_REPORT_CHANNEL", "1571003475179868270")
VPS_USD = float(os.environ.get("VPS_MONTHLY_USD", "3.00"))
FALLBACK_FX = 34.07
TH = timezone(timedelta(hours=7))
DRY = "--dry" in sys.argv
WRITE = "--file" in sys.argv


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="):
                v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return v or d


def fx_rate():
    """THB per USD from open.er-api.com, cached in growth/fx.json; fallback constant."""
    cache = SH / "growth" / "fx.json"
    try:
        import requests
        r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=12)
        rate = float(r.json()["rates"]["THB"])
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps({"rate": rate, "ts": int(datetime.now().timestamp()), "src": "open.er-api.com"}))
        return rate, "open.er-api.com"
    except Exception:
        try:
            return float(json.loads(cache.read_text())["rate"]), "cache"
        except Exception:
            return FALLBACK_FX, "fallback"


def month_rows():
    """[(ym, calls, tin, tout, usd, cron_usd, discord_usd)] from Hermes state.db."""
    out = {}
    if not STATE.exists():
        return out
    c = sqlite3.connect("file:" + str(STATE) + "?mode=ro", uri=True, timeout=5)
    for usd, ac, ts, calls, tin, tout in c.execute(
        "select coalesce(estimated_cost_usd,0), coalesce(actual_cost_usd,0), first_seen, "
        "coalesce(api_call_count,0), coalesce(input_tokens,0), coalesce(output_tokens,0) from session_model_usage"):
        d = datetime.fromtimestamp(ts, TH).strftime("%Y-%m")
        r = out.setdefault(d, {"calls": 0, "usd": 0.0, "cron": 0.0, "discord": 0.0, "tin": 0, "tout": 0})
        r["calls"] += calls or 0
        r["usd"] += float(usd or 0) + float(ac or 0)
        r["tin"] += tin or 0
        r["tout"] += tout or 0
    for ts, src, usd in c.execute(
        "select coalesce(started_at,0), coalesce(source,''), coalesce(estimated_cost_usd,0) from sessions"):
        d = datetime.fromtimestamp(ts, TH).strftime("%Y-%m")
        r = out.setdefault(d, {"calls": 0, "usd": 0.0, "cron": 0.0, "discord": 0.0, "tin": 0, "tout": 0})
        if src == "cron":
            r["cron"] += float(usd or 0)
        elif src == "discord":
            r["discord"] += float(usd or 0)
    return out


def script_usd():
    try:
        c = sqlite3.connect("file:" + str(SH / "growth" / "cost.db") + "?mode=ro", uri=True, timeout=5)
        return float(c.execute("select coalesce(sum(usd),0) from calls").fetchone()[0] or 0)
    except Exception:
        return 0.0


def fmt_m(n):
    return f"{n/1e6:.2f}M"


def load_subs():
    f = SH / "growth" / "subscriptions.json"
    try:
        return json.loads(f.read_text())
    except Exception:
        return {"items": [{"name": "VPS", "usd": VPS_USD, "kind": "fixed", "note": ""}]}


def build(ym, rows, rate, src):
    now = datetime.now(TH)
    r = rows.get(ym, {"calls": 0, "usd": 0.0, "cron": 0.0, "discord": 0.0, "tin": 0, "tout": 0})
    y, m = int(ym[:4]), int(ym[5:7])
    dim = (datetime(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)).day
    elapsed = dim if ym < now.strftime("%Y-%m") else now.day
    api = r["usd"]
    proj = api / elapsed * dim if elapsed else api
    subs = load_subs()
    items = subs.get("items", [])
    fixed = sum(float(i.get("usd", 0)) for i in items if i.get("kind") != "budget")
    budget = sum(float(i.get("usd", 0)) for i in items if i.get("kind") == "budget")
    total_budget = fixed + budget
    total_actual = fixed + api
    lines = [
        f"💸 **สรุปรายเดือน {ym}** (1 USD = {rate:.2f} THB, ที่มา {src})",
        f"token เข้า {fmt_m(r['tin'])} · ออก {fmt_m(r['tout'])} · {r['calls']} calls",
        "ค่าบริการรายเดือน:",
    ]
    for i in items:
        if i.get("kind") == "budget":
            lines.append(f"- {i['name']}: งบ {float(i['usd']):.2f} USD · ใช้จริง {api:.2f} USD ({api*rate:.0f} บาท) · แชท {r['discord']:.2f} · cron {r['cron']:.2f}")
        else:
            lines.append(f"- {i['name']}: {float(i['usd']):.2f} USD ({float(i['usd'])*rate:.0f} บาท)")
    lines += [
        f"รวมตามงบ: {total_budget:.2f} USD ({total_budget*rate:.0f} บาท)",
        f"รวมตามใช้จริง: {total_actual:.2f} USD ({total_actual*rate:.0f} บาท) · ถึงวันนี้ {elapsed}/{dim} วัน",
    ]
    if elapsed < dim and api > budget:
        lines.append(f"คาดสิ้นเดือน (API ตามอัตรานี้): {fixed+proj:.2f} USD ({(fixed+proj)*rate:.0f} บาท)")
    lines.append(f"เป้า 3 USD/เดือน: {'ผ่าน' if total_actual <= 3 else f'ไม่ผ่าน เกินไป {total_actual-3:.2f} USD'}")
    return "\n".join(lines), total_actual


def main():
    rows = month_rows()
    rate, src = fx_rate()
    now = datetime.now(TH).strftime("%Y-%m")
    prev = (datetime.now(TH).replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
    want = prev if "--prev" in sys.argv else now
    msg, _ = build(want, rows, rate, src)
    if "--both" in sys.argv:
        m2, _ = build(prev, rows, rate, src)
        msg = msg + "\n\n" + m2
    print(msg.replace("**", "") if DRY else msg)
    if WRITE:
        p = SH / "out" / f"cost_monthly_{want}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(msg + "\n")
        print("wrote", p)
    if DRY:
        return 0
    import requests
    r = requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=20)
    print("posted", r.status_code)
    return 0


if __name__ == "__main__":
    sys.exit(main())
