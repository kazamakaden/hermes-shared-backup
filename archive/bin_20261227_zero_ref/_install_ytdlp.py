#!/usr/bin/env python3
"""ติดตั้ง yt-dlp standalone ลง /usr/local/bin (host)"""
import os, urllib.request, stat

URL = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_linux"
DST = "/usr/local/bin/yt-dlp"
if not os.path.exists(DST):
    tmp = DST + ".part"
    urllib.request.urlretrieve(URL, tmp)
    os.chmod(tmp, 0o755)
    os.replace(tmp, DST)
print(DST, os.path.getsize(DST))
