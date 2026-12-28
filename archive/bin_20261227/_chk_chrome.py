#!/usr/bin/env python3
"""ตรวจ Chrome profile ว่ามีคุกกี้ของ gemini/flow/labs.google ไหม + เช็ก process"""
import pathlib, subprocess, sqlite3, shutil, tempfile

prof = pathlib.Path("/root/nlm-chrome")
print("profile exists:", prof.exists())
print("ps chrome:", subprocess.run("ps -eo pid,args | grep -i chrom | grep -v grep | head -5", shell=True, capture_output=True, text=True).stdout.strip()[:400] or "none")
ck = prof / "Default/Cookies"
print("cookies file:", ck.exists(), ck.stat().st_size if ck.exists() else 0)
tmp = tempfile.mktemp()
shutil.copy(ck, tmp)
con = sqlite3.connect(tmp)
rows = con.execute("select host_key, count(*), max(expires_utc) from cookies group by host_key").fetchall()
for h, n, e in rows:
    if "google" in h or "youtube" in h:
        print(f"  {h}: {n}")
print("total hosts:", len(rows))
