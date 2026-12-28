#!/usr/bin/env python3
"""ทดลองต่อ: ask (มี citation) + generate quiz (wait)"""
import subprocess

CLI = "/root/.local/venvs/nlm/bin/notebooklm"
nb = open("/root/hermes_shared/tmp/nlm_try_nb.txt").read().strip()

def run(*args, timeout=360):
    r = subprocess.run([CLI, *args], capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or "") + (r.stderr or "")

rc, out = run("ask", "-n", nb, "--new", "--json",
              "สรุป 4 ฟีเจอร์หลักของคลิปนี้สั้นๆ และตัวเลขเครดิต/โควตาที่คลิปอ้างถึงมีอะไรบ้าง")
print("ask rc", rc)
print(out[-2500:])

rc, out = run("generate", "quiz", "-n", nb, "--quantity", "fewer", "--difficulty", "easy", "--wait", "--json",
              "4 ฟีเจอร์ Gemini Pro ในคลิปนี้", timeout=420)
print("quiz rc", rc)
print(out[-1800:])
