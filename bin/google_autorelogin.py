#!/usr/bin/env python3
"""google_autorelogin.py - cron: ตรวจ Google refresh token ทั้ง default + udontech
- default หมดอายุ -> relogin อัตโนมัติผ่าน Chrome profile (xvfb + pwvenv)
- udontech หมดอายุ -> ไม่ auto (Chrome profile ผูกกับ default) แจ้งเตือนให้รันเอง
print ข้อความเฉพาะเมื่อมีปัญหา (เงียบเมื่อ token ยังใช้ได้) - log ทุกครั้งที่ logs/google_relogin.log"""
import json, subprocess, sys
from datetime import datetime, timezone

LOG = "/root/hermes_shared/logs/google_relogin.log"
REL = "/root/hermes_shared/bin/google_relogin.py"
ACCTS = [("default", "/root/.hermes/google_token.json"),
         ("udontech", "/root/.hermes/google_token_udontech.json")]


def log(msg, say=False):
    line = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") + " " + msg
    if say:
        print(line)
    try:
        with open(LOG, "a") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def probe(tok_path):
    try:
        d = json.load(open(tok_path))
    except Exception:
        return False
    body = ("client_id=%s&client_secret=%s&refresh_token=%s&grant_type=refresh_token"
            % (d.get("client_id", ""), d.get("client_secret", ""), d.get("refresh_token", "")))
    p = subprocess.run(["curl", "-4", "-sS", "--max-time", "20", "-o", "/dev/null", "-w", "%{http_code}",
                        "-X", "POST", "https://oauth2.googleapis.com/token",
                        "-H", "Content-Type: application/x-www-form-urlencoded", "-d", body],
                       capture_output=True, text=True)
    return p.stdout.strip() == "200"


def main():
    bad = []
    for acct, path in ACCTS:
        if probe(path):
            log("skip: %s token ยังใช้ได้" % acct)
            continue
        if acct != "default":
            log("%s: token หมดอายุ — รันเอง: cd /root/hermes_shared && xvfb-run -a /root/pwvenv/bin/python bin/google_relogin.py %s" % (acct, acct),
                say=True)
            bad.append(acct)
            continue
        log("relogin: default token หมดอายุ -> เริ่ม google_relogin.py default")
        p = subprocess.run(["xvfb-run", "-a", "/root/pwvenv/bin/python", REL, "default"],
                           capture_output=True, text=True, timeout=300, cwd="/root/hermes_shared")
        out = (p.stdout or "").strip()[-400:]
        err = (p.stderr or "").strip()[-400:]
        ok = p.returncode == 0 and probe(path)
        log("relogin: default rc=%s ok=%s out=%s err=%s" % (p.returncode, ok, out, err), say=True)
        if not ok:
            bad.append("default")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
