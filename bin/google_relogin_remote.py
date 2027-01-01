#!/usr/bin/env python3
"""google_relogin_remote.py — OAuth relogin for udontech where the human opens the URL
on their own machine and forwards localhost:8791 back to the host (ssh -L).

usage: google_relogin_remote.py [udontech] [timeout_sec]
Prints the auth URL, waits for the redirect code on 127.0.0.1:8791, exchanges and writes the token.
"""
import json, socket, sys, threading, http.server, urllib.parse, time, subprocess
from datetime import datetime, timedelta, timezone

_orig = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _orig(*a, **k) if r[0] == socket.AF_INET]

ACCT = sys.argv[1] if len(sys.argv) > 1 else "udontech"
TIMEOUT = int(sys.argv[2]) if len(sys.argv) > 2 else 900
PORT = 8791
CS = json.load(open("/root/.hermes/google_client_secret.json"))["installed"]
SCOPE_UDON = ["openid", "email", "profile",
              "https://www.googleapis.com/auth/calendar",
              "https://www.googleapis.com/auth/drive",
              "https://www.googleapis.com/auth/gmail.modify"]
SCOPES = SCOPE_UDON
got = {}


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        if "code" in q:
            got["code"] = q["code"][0]
        if "error" in q:
            got["error"] = q["error"][0]
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write("<h2>OK ปิดหน้านี้ได้</h2>".encode())

    def log_message(self, *a):
        pass


def exchange(code):
    data = {"code": code, "client_id": CS["client_id"], "client_secret": CS["client_secret"],
            "redirect_uri": f"http://localhost:{PORT}", "grant_type": "authorization_code"}
    body = "&".join(f"{k}={urllib.parse.quote(v, safe='')}" for k, v in data.items())
    p = subprocess.run(["curl", "-4", "-sS", "--max-time", "60", "-X", "POST",
                        "https://oauth2.googleapis.com/token",
                        "-H", "Content-Type: application/x-www-form-urlencoded", "-d", body],
                       capture_output=True, text=True)
    res = json.loads(p.stdout)
    if "error" in res:
        raise SystemExit("TOKEN ERROR: %s | %s" % (res.get("error"), res.get("error_description", "")[:300]))
    exp = (datetime.now(timezone.utc) + timedelta(seconds=int(res.get("expires_in", 3600)))).isoformat().replace("+00:00", "Z")
    tok = {"type": "authorized_user", "client_id": CS["client_id"], "client_secret": CS["client_secret"],
           "refresh_token": res.get("refresh_token", ""), "token": res["access_token"],
           "expiry": exp, "scopes": res.get("scope", "").split(), "universe_domain": "googleapis.com"}
    out = "/root/.hermes/google_token.json" if ACCT == "default" else f"/root/.hermes/google_token_{ACCT}.json"
    json.dump(tok, open(out, "w"), indent=2)
    print("OK account=%s file=%s refresh=%s scopes=%d" % (ACCT, out, "yes" if tok["refresh_token"] else "no", len(tok["scopes"])), flush=True)


def main():
    srv = http.server.HTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    hint = "kaminsunta@gmail.com" if ACCT == "default" else "69319010015@udontech.ac.th"
    auth = "https://accounts.google.com/o/oauth2/auth?" + urllib.parse.urlencode({
        "client_id": CS["client_id"], "redirect_uri": f"http://localhost:{PORT}", "response_type": "code",
        "scope": " ".join(SCOPES), "access_type": "offline", "prompt": "consent", "login_hint": hint})
    print("URL:", auth, flush=True)
    end = time.time() + TIMEOUT
    while "code" not in got and "error" not in got and time.time() < end:
        time.sleep(1)
    if "code" in got:
        exchange(got["code"])
    else:
        raise SystemExit("NO CODE — got=%s" % got)


if __name__ == "__main__":
    main()
