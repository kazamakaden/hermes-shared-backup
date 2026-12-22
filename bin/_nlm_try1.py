#!/usr/bin/env python3
"""ทดลอง Gemini Notebook (NotebookLM): create + add YouTube source"""
import json, re, subprocess, sys, time

CLI = "/root/.local/venvs/nlm/bin/notebooklm"
VID = "https://www.youtube.com/watch?v=vMoLWjCdEmA"

def run(*args, timeout=240):
    r = subprocess.run([CLI, *args], capture_output=True, text=True, timeout=timeout)
    out = (r.stdout or "") + (r.stderr or "")
    return r.returncode, out

rc, out = run("create", "ทดลอง Gemini Notebook — 4 ฟีเจอร์ (21 ธ.ค.)")
print("create rc", rc)
print(out[-800:])
m = re.search(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", out)
if not m:
    print("NO NB ID"); sys.exit(1)
nb = m.group(1)
open("/root/hermes_shared/tmp/nlm_try_nb.txt", "w").write(nb)
print("NB:", nb)

rc, out = run("source", "add", "-n", nb, "--type", "youtube", VID, "--timeout", "120", timeout=300)
print("add rc", rc)
print(out[-1000:])
for i in range(12):
    rc, out = run("source", "list", "-n", nb)
    print("--- list try", i, "---")
    print(out[-600:])
    if "processing" not in out.lower() and "pending" not in out.lower():
        break
    time.sleep(10)
