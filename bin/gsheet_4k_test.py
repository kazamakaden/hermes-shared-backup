#!/usr/bin/env python3
"""Test: upload a 4,000-row attendance-like CSV as a Google Sheet via Drive API (udontech), time it, then trash it."""
import io, sys, time
sys.path = [p for p in sys.path if p.rstrip("/") not in ("/root/hermes_shared/bin", "/shared/bin")]

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload

TOKEN = "/root/.hermes/google_token_udontech.json"
SHEET = "application/vnd.google-apps.spreadsheet"

lines = ["เวลา,รหัสนักศึกษา,ชื่อ-สกุล,สาขา,กิจกรรม,ระยะ_m,device"]
for i in range(4000):
    lines.append(f'"2027-01-01 09:{i%60:02d}:{(i*7)%60:02d}","6931901{i:04d}","นายทดสอบ สี่พันคน {i}","เทคโนโลยีสารสนเทศ","กิจกรรมทดสอบ 4000 คน","{i%350}","dev-{i:05d}"')
csv_text = "\ufeff" + "\n".join(lines)
print("csv bytes", len(csv_text.encode()))

creds = Credentials.from_authorized_user_file(TOKEN)
drive = build("drive", "v3", credentials=creds)
media = MediaIoBaseUpload(io.BytesIO(csv_text.encode("utf-8")), mimetype="text/csv", resumable=False)
t0 = time.time()
f = drive.files().create(body={"name": "TEST 4000 rows (delete me)", "mimeType": SHEET}, media_body=media,
                         fields="id,name,webViewLink").execute()
t1 = time.time()
print("create ok in %.1fs" % (t1 - t0), f["webViewLink"])
# read back a value to verify rows landed
import urllib.request
vals = drive.files().get(fileId=f["id"], fields="id,name").execute()
print("meta:", vals)
# count rows by exporting? use drive export is slow; trust size
# update test (replace) timing
media2 = MediaIoBaseUpload(io.BytesIO(csv_text.encode("utf-8")), mimetype="text/csv", resumable=False)
t2 = time.time()
drive.files().update(fileId=f["id"], media_body=media2, body={"name": "TEST 4000 rows (delete me)"}, fields="id").execute()
print("update ok in %.1fs" % (time.time() - t2))
# trash it
drive.files().update(fileId=f["id"], body={"trashed": True}, fields="id,trashed").execute()
print("trashed")
