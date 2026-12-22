#!/usr/bin/env python3
import json, subprocess

CLI = "/root/.local/venvs/nlm/bin/notebooklm"
nb = open("/root/hermes_shared/tmp/nlm_try_nb.txt").read().strip()

def run(*args, timeout=240):
    r = subprocess.run([CLI, *args], capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or "") + (r.stderr or "")

rc, out = run("artifact", "get", "-n", nb, "99289e80-98fa-4c6b-9123-84ff059f6e99", "--json")
print("quiz get rc", rc)
print(out[:2500])

rc, out = run("ask", "-n", nb, "--new", "--json", "ตัวเลขเครดิต Google Flow ในคลิปคือเท่าไร และภาพใช้กี่เครดิต")
try:
    d = json.loads(out[out.index("{"):])
    print("answer:", d.get("answer", "")[:600])
    print("citations:", len(d.get("references", []) or d.get("citations", []) or []))
except Exception as e:
    print("parse err", e, out[:300])
