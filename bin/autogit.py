#!/usr/bin/env python3
"""autogit.py — commit + push /shared (hermes-shared-backup) พร้อมสแกน secret
usage: autogit.py ["commit message"] [--no-push]"""
import os, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
import pathlib, re, subprocess, sys, time

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
DENY = (".env", ".notify_token", ".backup_pass", "google_token", "client_secret", "cookies")
PAT = [re.compile(r"AIza[0-9A-Za-z_\-]{20,}"), re.compile(r"sk-[A-Za-z0-9]{20,}"),
       re.compile(r"ghp_[A-Za-z0-9]{20,}"), re.compile(r"xox[bp]-[A-Za-z0-9\-]{10,}"),
       re.compile(r"-----BEGIN (RSA |OPENSSH )?PRIVATE KEY"), re.compile(r"refresh_token\"\s*:\s*\"[^\"]{20,}")]


def git(*args, timeout=120):
    return subprocess.run(["git"] + list(args), cwd=str(SH), capture_output=True, text=True, timeout=timeout)


def main():
    a = sys.argv[1:]
    do_push = "--no-push" not in a
    msg = " ".join(x for x in a if not x.startswith("--")).strip() or f"autogit snapshot {time.strftime('%Y-%m-%d %H:%M')}"
    git("add", "-A")
    names = [n for n in git("diff", "--cached", "--name-only").stdout.splitlines() if n.strip()]
    bad_files = [n for n in names if any(k in n.lower() for k in DENY)]
    if bad_files:
        git("reset", "-q"); print("BLOCKED secret file:", bad_files); return 2
    diff = git("diff", "--cached", "-U0").stdout
    hits = [p.pattern[:20] for p in PAT if p.search(diff)]
    if hits:
        git("reset", "-q"); print("BLOCKED secret pattern in diff:", hits); return 2
    if not git("diff", "--cached", "--name-only").stdout.strip():
        print("nothing to commit"); return 0
    r = git("commit", "-m", msg, timeout=180)
    if r.returncode != 0:
        print("commit fail:", (r.stderr or r.stdout)[:300]); return 1
    print("committed:", msg, "|", len(names), "files")
    if do_push:
        import os as _os
        env = dict(_os.environ, GIT_SSH_COMMAND="ssh -i /root/.ssh/id_ed25519_github -o IdentitiesOnly=yes -o StrictHostKeyChecking=no")
        p = subprocess.run(["git", "push", "origin", "HEAD"], cwd=str(SH), capture_output=True, text=True, timeout=180, env=env)
        print("push:", p.returncode, (p.stderr or p.stdout).strip()[:200])
    return 0


if __name__ == "__main__":
    sys.exit(main())
