#!/usr/bin/env python3
"""gauth_exchange.py — แลก OAuth code -> token (ไม่ต้องใช้ pending session)
usage: gauth_exchange.py "<code หรือ full redirect url>" [account_name]
"""
import json, socket, sys, urllib.parse, subprocess
from datetime import datetime, timedelta, timezone

_orig = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _orig(*a, **k) if r[0] == socket.AF_INET]

TOKEN = "/root/.hermes/google_token.json"
CS = "/root/.hermes/google_client_secret.json"
TAIL = "/usr/share/zoneinfo/Asia/Bangkok"

def main():
    raw = sys.argv[1].strip()
    acct = sys.argv[2] if len(sys.argv) > 2 else "default"
    code = raw
    if "code=" in raw:
        code = urllib.parse.parse_qs(urllib.parse.urlparse(raw).query)["code"][0]
    code = urllib.parse.unquote(code)
    cs = json.load(open(CS))["installed"]
    data = {"code": code, "client_id": cs["client_id"], "client_secret": cs["client_secret"],
            "redirect_uri": "http://localhost:1", "grant_type": "authorization_code"}
    body = "&".join(f"{k}={urllib.parse.quote(v, safe='')}" for k, v in data.items())
    proc = subprocess.run(["curl", "-4", "-sS", "--max-time", "60", "-X", "POST",
                           "https://oauth2.googleapis.com/token",
                           "-H", "Content-Type: application/x-www-form-urlencoded",
                           "-d", body], capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit("curl failed: " + proc.stderr[:300])
    res = json.loads(proc.stdout)
    if "error" in res:
        raise SystemExit(f"TOKEN ERROR: {res.get('error')} | {res.get('error_description','')[:300]}")
    expiry = (datetime.now(timezone.utc) + timedelta(seconds=int(res.get("expires_in", 3600)))).isoformat().replace("+00:00", "Z")
    tok = {"type": "authorized_user", "client_id": cs["client_id"], "client_secret": cs["client_secret"],
           "refresh_token": res.get("refresh_token", ""), "token": res["access_token"],
           "expiry": expiry, "scopes": res.get("scope", "").split(), "universe_domain": "googleapis.com"}
    out = TOKEN if acct == "default" else f"/root/.hermes/google_token_{acct}.json"
    json.dump(tok, open(out, "w"), indent=2)
    print(f"OK account={acct} token={out} refresh={'yes' if tok['refresh_token'] else 'no'} scopes={len(tok['scopes'])}")
    # แสดงอีเมลที่ผูก
    r2 = subprocess.run(["curl", "-4", "-sS", "--max-time", "30",
        "https://www.googleapis.com/oauth2/v3/userinfo",
        "-H", "Authorization: Bearer " + res["access_token"]], capture_output=True, text=True)
    try:
        info = json.loads(r2.stdout)
        print("email:", info.get("email"))
    except Exception:
        print("email: ?")

if __name__ == "__main__":
    main()
