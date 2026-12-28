#!/usr/bin/env python3
import json, subprocess

CLI = "/root/.local/venvs/nlm/bin/notebooklm"
nb = open("/root/hermes_shared/tmp/nlm_try_nb.txt").read().strip()

def run(*args, timeout=180):
    r = subprocess.run([CLI, *args], capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or "") + (r.stderr or "")

rc, out = run("artifact", "list", "-n", nb, "--json")
print("list rc", rc); print(out[-1200:])
# ลอง get quiz
rc, out = run("artifact", "get", "-n", nb, "--json")
print("get rc", rc); print(out[:200])
