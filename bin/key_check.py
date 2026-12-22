#!/usr/bin/env python3
"""key_check.py — ตรวจ DeepSeek/Groq/Gemini key · เงียบถ้าปกติ · แจ้ง Discord ถ้า error/ยอดหมด · usage: key_check.py [--dry]"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import json, pathlib, time
import requests

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
ENVF = pathlib.Path("/root/.hermes/.env"); STATE = SH / "growth" / "keycheck_state.json"
CH = os.environ.get("WATCHDOG_ALERT_CHANNEL", "1571003475179868270"); DRY = "--dry" in sys.argv


def env(k):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v


def probe(name, url, hdr=True):
    k = env(name + "_API_KEY")
    if not k: return name + ": no key"
    h = {"Authorization": "Bearer " + k} if hdr else {}
    try:
        r = requests.get(url, headers=h, timeout=15)
    except Exception as e:                                        # noqa: BLE001
        return f"{name}: {type(e).__name__}"
    if r.status_code in (401, 402, 403): return f"{name}: HTTP {r.status_code} (key/credit)"
    if r.status_code != 200: return f"{name}: HTTP {r.status_code}"
    return ""

PROBES = [("DEEPSEEK", "https://api.deepseek.com/user/balance"),
          ("GROQ", "https://api.groq.com/openai/v1/models"),
          ("GEMINI", "https://generativelanguage.googleapis.com/v1beta/models?key=" + env("GEMINI_API_KEY"), False)]


def google_probe(path="/root/.hermes/google_token.json", label="GOOGLE"):
    """เช็ค Google OAuth refresh token ยังใช้ได้ไหม (ถ้า testing app ครบ 7 วันจะ invalid_grant)"""
    try:
        d = json.loads(pathlib.Path(path).read_text())
    except Exception:                                          # noqa: BLE001
        return f"{label}: no token"
    data = {"client_id": d.get("client_id", ""), "client_secret": d.get("client_secret", ""),
            "refresh_token": d.get("refresh_token", ""), "grant_type": "refresh_token"}
    try:
        r = requests.post("https://oauth2.googleapis.com/token", data=data, timeout=15)
    except Exception as e:                                     # noqa: BLE001
        return f"{label}: {type(e).__name__}"
    if r.status_code == 200: return ""
    try: err = r.json().get("error", str(r.status_code))
    except Exception: err = str(r.status_code)                 # noqa: BLE001
    return f"{label}: {err} — ต้องรัน bin/google_relogin.py {label.split('-')[-1].lower()} ใหม่"


def main():
    probs = [p for p in (probe(*x) for x in PROBES) if p]
    for path, label in [("/root/.hermes/google_token.json", "GOOGLE"),
                        ("/root/.hermes/google_token_udontech.json", "GOOGLE-UDON")]:
        g = google_probe(path, label)
        if g: probs.append(g)
    if not probs:
        STATE.write_text(json.dumps({"sig": "clean", "ts": time.time()}))
        print("silent: deepseek/groq/gemini/google ปกติ")
        return 0
    msg = "⚠️ **key_check — พบปัญหา**\n" + "\n".join(probs)
    try: prev = json.loads(STATE.read_text())
    except Exception: prev = {}
    if DRY:
        print("DRY:", msg.replace("\n", " | ")); return 0
    if prev.get("sig") == msg and time.time() - prev.get("ts", 0) < 86400:
        print("silent: แจ้งไปแล้ว"); return 0
    r = requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
    STATE.write_text(json.dumps({"sig": msg, "ts": time.time()}))
    print("posted", r.status_code, "|", " ".join(probs)); return 0


if __name__ == "__main__":
    sys.exit(main())
