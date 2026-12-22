#!/usr/bin/env python3
"""google_relogin.py — re-auth Google OAuth อัตโนมัติผ่าน Chrome profile (nlm-chrome)
usage: google_relogin.py [default|udontech]   (รันบน host: xvfb-run -a <py> ... )"""
import json, socket, sys, threading, http.server, urllib.parse, time, subprocess
from datetime import datetime, timedelta, timezone

_orig = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _orig(*a, **k) if r[0] == socket.AF_INET]

ACCT = sys.argv[1] if len(sys.argv) > 1 else "default"
PROFILE = "/root/nlm-chrome"
PORT = 8791
CS = json.load(open("/root/.hermes/google_client_secret.json"))["installed"]
SCOPE_DEFAULT = ["openid", "email", "profile",
                 "https://www.googleapis.com/auth/contacts.readonly",
                 "https://www.googleapis.com/auth/drive",
                 "https://www.googleapis.com/auth/calendar",
                 "https://www.googleapis.com/auth/documents",
                 "https://www.googleapis.com/auth/gmail.modify",
                 "https://www.googleapis.com/auth/gmail.readonly",
                 "https://www.googleapis.com/auth/gmail.send",
                 "https://www.googleapis.com/auth/spreadsheets"]
SCOPE_UDON = ["openid", "email", "profile",
              "https://www.googleapis.com/auth/calendar",
              "https://www.googleapis.com/auth/drive",
              "https://www.googleapis.com/auth/gmail.modify"]
SCOPES = SCOPE_DEFAULT if ACCT == "default" else SCOPE_UDON
CLICK_TEXTS = ["Continue", "ดำเนินการต่อ", "Allow", "อนุญาต", "Advanced", "ขั้นสูง",
               "Continue", "Yes, I'm in", "ยืนยัน"]
got = {}


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        if "code" in q:
            got["code"] = q["code"][0]
        if "error" in q:
            got["error"] = q["error"][0]
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
        self.wfile.write("<h2>OK ปิดหน้านี้ได้</h2>".encode())
    def log_message(self, *a): pass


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
    r = subprocess.run(["curl", "-4", "-sS", "--max-time", "30", "https://www.googleapis.com/oauth2/v3/userinfo",
                        "-H", "Authorization: Bearer " + res["access_token"]], capture_output=True, text=True)
    try:
        email = json.loads(r.stdout).get("email")
    except Exception:
        email = "?"
    print("OK account=%s file=%s refresh=%s email=%s scopes=%d" % (ACCT, out, "yes" if tok["refresh_token"] else "no", email, len(tok["scopes"])))


def main():
    srv = http.server.HTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    auth = "https://accounts.google.com/o/oauth2/auth?" + urllib.parse.urlencode({
        "client_id": CS["client_id"], "redirect_uri": f"http://localhost:{PORT}", "response_type": "code",
        "scope": " ".join(SCOPES), "access_type": "offline", "prompt": "consent", "login_hint": os_hint()})
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(PROFILE, channel="chrome", headless=False,
                                                    args=["--no-sandbox", "--disable-dev-shm-usage"])
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(auth, timeout=60000)
        end = time.time() + 150
        shot = False
        while "code" not in got and "error" not in got and time.time() < end:
            page.wait_for_timeout(1500)
            if "/localhost:" in page.url or "accounts.google.com" not in page.url:
                continue
            if not shot:
                try:
                    page.screenshot(path="/root/hermes_shared/tmp/relogin.png")
                except Exception:
                    pass
                shot = True
            for t in CLICK_TEXTS:
                try:
                    el = page.get_by_role("button", name=t)
                    if el.count() > 0 and el.first.is_visible() and el.first.is_enabled():
                        el.first.click(timeout=3000); page.wait_for_timeout(1500); break
                except Exception:
                    pass
            boxes = page.locator('input[type="checkbox"]')
            for i in range(boxes.count()):
                try:
                    b = boxes.nth(i)
                    if b.is_visible() and not b.is_checked():
                        b.click(force=True)
                except Exception:
                    pass
        final = {"url": page.url, "title": page.title()}
        ctx.close()
    if "code" in got:
        exchange(got["code"])
    else:
        raise SystemExit("NO CODE — got=%s final=%s" % (got, final))


def os_hint():
    return "kaminsunta@gmail.com" if ACCT == "default" else "69319010015@udontech.ac.th"


if __name__ == "__main__":
    main()
