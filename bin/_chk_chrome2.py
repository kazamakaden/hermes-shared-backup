#!/usr/bin/env python3
import subprocess, time, pathlib, sqlite3, shutil, tempfile
out = subprocess.run("ps -eo pid,etimes,args | grep -i chrom | grep -v grep", shell=True, capture_output=True, text=True).stdout
print(out[:1200] or "no chrome")
for prof in ["/root/nlm-chrome", "/home/pn/.hermes/bot-desktop/browser-profile"]:
    ck = pathlib.Path(prof) / "Default/Cookies"
    if ck.exists():
        st = ck.stat()
        print(prof, "Cookies mtime", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)))
        tmp = tempfile.mktemp(); shutil.copy(ck, tmp)
        try:
            con = sqlite3.connect(tmp)
            rows = con.execute("select host_key, count(*) from cookies where host_key like '%google%' group by host_key").fetchall()
            print("  ", rows)
            n = con.execute("select count(*) from cookies where name like '%PSID%'").fetchone()[0]
            print("   PSID-ish cookies:", n)
        except Exception as e:
            print("  err", e)
