#!/usr/bin/env python3
"""Hermes shell hook (event: pre_llm_call) that injects a cost banner into the
next turn when the ACTIVE session model is an expensive tier, and warns when a
cheap model is running during DeepSeek peak-pricing hours.

Install:
  1. copy to $HERMES_HOME/agent-hooks/model-cost-guard.py  (chmod +x)
  2. add to config.yaml (validate with `hermes config check` afterwards):

       hooks:
         pre_llm_call:
           - command: /root/.hermes/agent-hooks/model-cost-guard.py
             timeout: 15
       hooks_auto_accept: true

  3. `hermes hooks list` / `hermes hooks doctor` / `hermes hooks test pre_llm_call`
  4. user-run gateway restart (a gateway cannot restart itself)

Why read state.db instead of config.yaml: /model switches are stored per
session in `sessions.model`, so config.yaml keeps reporting the startup default
and never sees the switch. The same row carries `estimated_cost_usd`.

Cooldown (30 min, per session, per tier) keeps the banner from repeating every
turn and from polluting the prompt cache.
"""
import json, os, re, sqlite3, sys, time
from datetime import datetime, timezone, timedelta

TH = timezone(timedelta(hours=7))
STATE_DIR = os.path.join(os.path.expanduser("~"), ".hermes", "agent-hooks", ".cost-guard")
COOLDOWN_S = 1800

PRICE = {
    "pro": "input $0.66-1.32 /1M, output $1.98-3.96 /1M (~4.4x flash)",
    "flash": "input $0.15-0.30 /1M, output $0.60-1.20 /1M",
}


def hermes_home(profile: str) -> str:
    """Multiplexed gateways fire one hook for many profiles; honour the payload."""
    home = os.environ.get("HERMES_HOME")
    if home:
        return home
    if not profile or profile == "default":
        return os.path.expanduser("~/.hermes")
    return os.path.expanduser(f"~/.hermes/profiles/{profile}")


def session_row(home: str, sid: str):
    db = os.path.join(home, "state.db")
    try:
        c = sqlite3.connect("file:" + db + "?mode=ro", uri=True, timeout=3)
        return c.execute(
            "select model, coalesce(estimated_cost_usd,0) from sessions where id=?", (sid,)
        ).fetchone()
    except Exception:
        return None


def config_model(home: str) -> str:
    try:
        txt = open(os.path.join(home, "config.yaml"), encoding="utf-8").read()
        m = re.search(r"^model:\s*$.*?^\s+default:\s*(\S+)", txt, re.S | re.M)
        return m.group(1).strip("\"'") if m else ""
    except Exception:
        return ""


def is_peak(now_utc: datetime) -> bool:
    """Peak = 01-04 and 06-10 UTC Mon-Fri (Chinese business hours)."""
    if now_utc.weekday() > 4:
        return False
    return (1 <= now_utc.hour < 4) or (6 <= now_utc.hour < 10)


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        print("{}")
        return
    sid = payload.get("session_id") or ""
    home = hermes_home(payload.get("profile") or "default")

    row = session_row(home, sid) if sid else None
    model = (os.environ.get("COST_GUARD_TEST_MODEL") or (row[0] if row and row[0] else "")
             or config_model(home) or "").lower()
    spent = float(row[1]) if row and row[1] else 0.0

    now_utc = datetime.now(timezone.utc)
    peak, th = is_peak(now_utc), now_utc.astimezone(TH).strftime("%H:%M")

    if "pro" in model:
        tier = "pro"
    elif "flash" in model:
        tier = "flash"
    else:
        print("{}")
        return

    os.makedirs(STATE_DIR, exist_ok=True)
    mark = os.path.join(STATE_DIR, re.sub(r"[^A-Za-z0-9_.-]", "_", sid or "noid"))
    try:
        last = json.load(open(mark))
    except Exception:
        last = {}
    if time.time() - float(last.get("ts", 0)) < COOLDOWN_S and last.get("tier") == tier:
        print("{}")
        return

    window = "PEAK (full price)" if peak else "OFF-PEAK (half price)"
    if tier == "pro":
        msg = (
            f"COST GUARD: this session runs a pro-tier model ({model}) at {PRICE['pro']}. "
            f"DeepSeek pro is not smarter than flash on published indices — it is only worth "
            f"its price when the task genuinely needs it. Thai time {th} = {window}. "
            f"Session spend so far ~${spent:.3f}. Answer tersely and tell the user they can "
            f"switch back to deepseek-flash if the task is not hard."
        )
    elif peak:
        msg = (
            f"Thai time {th} = DeepSeek PEAK (full price, 2x off-peak; peak is 08:00-11:00 and "
            f"13:00-17:00 Mon-Fri). If there is heavy non-urgent work in this turn, tell the user "
            f"it is cheaper after 17:00 or overnight."
        )
    else:
        print("{}")
        return

    try:
        json.dump({"ts": time.time(), "tier": tier}, open(mark, "w"))
    except Exception:
        pass
    print(json.dumps({"context": msg}, ensure_ascii=False))


if __name__ == "__main__":
    main()
