#!/usr/bin/env python3
"""autogit.py — commit + push /shared (hermes-shared-backup) พร้อมสแกน secret
usage: autogit.py ["commit message"] [--no-push]"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import json, pathlib, re, subprocess, sys, time

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DENY = (".env", ".notify_token", ".backup_pass", "google_token", "client_secret", "cookies")
PAT = [re.compile(r"AIza[0-9A-Za-z_\-]{20,}"), re.compile(r"sk-[A-Za-z0-9]{20,}"),
       re.compile(r"ghp_[A-Za-z0-9]{20,}"), re.compile(r"xox[bp]-[A-Za-z0-9\-]{10,}"),
       re.compile(r"-----BEGIN (RSA |OPENSSH )?PRIVATE KEY"), re.compile(r"refresh_token\"\s*:\s*\"[^\"]{20,}")]


def git(*args, timeout=120):
    return subprocess.run(["git"] + list(args), cwd=str(SH), capture_output=True, text=True, timeout=timeout)


def notify(msg):
    """แจ้ง Discord เมื่อ autogit ถูกบล็อก/ล้ม (ไม่ให้พังเงียบ)"""
    try:
        tok = ""
        for l in pathlib.Path("/root/.hermes/.env").read_text(errors="replace").splitlines():
            if l.startswith("DISCORD_BOT_TOKEN="):
                tok = l.split("=", 1)[1].strip().strip('"').strip("'")
        if not tok:
            return
        body = json.dumps({"content": msg[:1900], "allowed_mentions": {"parse": []}})
        p = pathlib.Path("/tmp/autogit_notify.json")
        p.write_text(body, encoding="utf-8")
        subprocess.run(["curl", "-sS", "-X", "POST",
                        "https://discord.com/api/v10/channels/1571003475179868270/messages",
                        "-H", "Authorization: Bot " + tok,
                        "-H", "Content-Type: application/json", "-d", "@" + str(p)],
                       capture_output=True, text=True, timeout=20)
    except Exception:
        pass


def secret_files(names):
    """ไฟล์ที่ชื่อส่อว่าเป็นความลับ — ยกเว้นสคริปต์ .py/.sh/.md ที่แค่ชื่อมีคำว่า cookies (PAT ตรวจเนื้อหาแล้ว)"""
    out = []
    for n in names:
        low = n.lower()
        for k in DENY:
            if k == "cookies" and low.endswith((".py", ".sh", ".md")):
                continue
            if k in low:
                out.append(n)
                break
    return out


def main():
    a = sys.argv[1:]
    do_push = "--no-push" not in a
    msg = " ".join(x for x in a if not x.startswith("--")).strip() or f"autogit snapshot {time.strftime('%Y-%m-%d %H:%M')}"
    git("add", "-A")
    names = [n for n in git("diff", "--cached", "--name-only").stdout.splitlines() if n.strip()]
    bad_files = secret_files(names)
    if bad_files:
        git("reset", "-q"); print("BLOCKED secret file:", bad_files)
        notify("⚠️ autogit ถูกบล็อก (secret file): " + ", ".join(bad_files[:3]))
        return 2
    diff = git("diff", "--cached", "-U0").stdout
    hits = [p.pattern[:20] for p in PAT if p.search(diff)]
    if hits:
        git("reset", "-q"); print("BLOCKED secret pattern in diff:", hits)
        notify("⚠️ autogit ถูกบล็อก (secret pattern): " + ", ".join(hits[:3]))
        return 2
    if not git("diff", "--cached", "--name-only").stdout.strip():
        print("nothing to commit"); return 0
    r = git("commit", "-m", msg, timeout=180)
    if r.returncode != 0:
        print("commit fail:", (r.stderr or r.stdout)[:300])
        notify("⚠️ autogit commit ล้ม: " + (r.stderr or r.stdout)[:150])
        return 1
    print("committed:", msg, "|", len(names), "files")
    if do_push:
        import os as _os
        env = dict(_os.environ, GIT_SSH_COMMAND="ssh -i /root/.ssh/id_ed25519_github -o IdentitiesOnly=yes -o StrictHostKeyChecking=no")
        p = subprocess.run(["git", "push", "origin", "HEAD"], cwd=str(SH), capture_output=True, text=True, timeout=180, env=env)
        print("push:", p.returncode, (p.stderr or p.stdout).strip()[:200])
        if p.returncode != 0:
            notify("⚠️ autogit push ล้ม: " + (p.stderr or p.stdout)[:150])
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
