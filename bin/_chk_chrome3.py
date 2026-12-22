#!/usr/bin/env python3
import pathlib, time, sqlite3, shutil, tempfile, subprocess
for prof in ["/home/pn/.hermes/bot-desktop/browser-profile"]:
    ck = pathlib.Path(prof) / "Default/Cookies"
    print(prof, ck.exists())
    if ck.exists():
        st = ck.stat()
        print("  mtime:", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)), "size", st.st_size)
        tmp = tempfile.mktemp(); shutil.copy(ck, tmp)
        con = sqlite3.connect(tmp)
        rows = con.execute("select host_key, count(*) from cookies where host_key like '%google%' or host_key like '%youtube%' group by host_key").fetchall()
        print("  ", rows)
print(subprocess.run("ls -la /home/pn/.hermes/bot-desktop/browser-profile/Default/ | head -12", shell=True, capture_output=True, text=True).stdout)
print("whoami display:", subprocess.run("who; echo DISPLAY=$DISPLAY; ps -eo user,pid,args | grep -E 'Xvfb|Xorg|x11vnc|vnc' | grep -v grep", shell=True, capture_output=True, text=True).stdout[:600])
