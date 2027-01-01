#!/usr/bin/env python3
"""Sync check-in attendance (SQLite) to a Google Sheet (udontech account, Drive scope).

Each event gets one Google Sheets file named `เช็กอินกิจกรรม <EV> (<event name>)`.
Rows are rewritten each sync (whole file replaced via CSV import).

Run with the Hermes venv python that has google-api-python-client:
  <venv>/bin/python /root/hermes_shared/bin/checkin_gsheet_sync.py [EV ...]
"""
import io
import json
import sqlite3
import sys
from pathlib import Path

# bin/ contains queue.py which shadows the stdlib module; drop this dir from sys.path
sys.path = [p for p in sys.path if p.rstrip("/") not in ("/root/hermes_shared/bin", "/shared/bin", str(Path(__file__).resolve().parent))]

TOKEN = "/root/.hermes/google_token_udontech.json"
DB = Path("/root/hermes_shared/checkin/data.sqlite")
STATE = Path("/root/hermes_shared/checkin/gsheet_state.json")
SHEET_MIME = "application/vnd.google-apps.spreadsheet"


def fmt(ms):
    import time
    t = time.gmtime(ms / 1000 + 7 * 3600)
    return time.strftime("%Y-%m-%d %H:%M:%S", t)


def build_csv(ev_row, att_rows):
    lines = ["เวลา,รหัสนักศึกษา,ชื่อ-สกุล,สาขา,กิจกรรม,ระยะ_m,device"]
    for r in att_rows:
        vals = [fmt(r["ts_ms"]), r["student_id"], r["name"], r["branch"], ev_row["name"], r["distance_m"], r["device"]]
        lines.append(",".join('"' + str(v).replace('"', '""') + '"' for v in vals))
    return "\ufeff" + "\n".join(lines)


def main():
    evs = sys.argv[1:]
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    if evs:
        q = "SELECT * FROM events WHERE id IN (%s)" % ",".join("?" * len(evs))
        events = con.execute(q, evs).fetchall()
    else:
        events = con.execute("SELECT * FROM events ORDER BY id").fetchall()

    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaIoBaseUpload

    creds = Credentials.from_authorized_user_file(TOKEN)
    drive = build("drive", "v3", credentials=creds)

    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    results = []
    for ev in events:
        rows = con.execute("SELECT * FROM attendance WHERE activity_id=? ORDER BY ts_ms", (ev["id"],)).fetchall()
        csv_text = build_csv(ev, rows)
        media = MediaIoBaseUpload(io.BytesIO(csv_text.encode("utf-8")), mimetype="text/csv", resumable=False)
        fid = (state.get(ev["id"]) or {}).get("file_id")
        name = f"เช็กอินกิจกรรม {ev['id']} ({ev['name']})"
        action = "updated"
        try:
            if fid:
                drive.files().update(fileId=fid, media_body=media,
                                     body={"name": name, "mimeType": SHEET_MIME},
                                     fields="id,name,webViewLink").execute()
            else:
                action = "created"
                f = drive.files().create(body={"name": name, "mimeType": SHEET_MIME}, media_body=media,
                                         fields="id,name,webViewLink").execute()
                fid = f["id"]
        except Exception as e:  # noqa: BLE001
            action = "created_fallback (%s)" % str(e)[:80]
            f = drive.files().create(body={"name": name, "mimeType": SHEET_MIME}, media_body=media,
                                     fields="id,name,webViewLink").execute()
            fid = f["id"]
        meta = drive.files().get(fileId=fid, fields="id,name,webViewLink").execute()
        state[ev["id"]] = {"file_id": fid, "url": meta.get("webViewLink"), "synced_at": fmt(__import__("time").time() * 1000),
                           "rows": len(rows)}
        results.append({"event": ev["id"], "rows": len(rows), "action": action, "url": meta.get("webViewLink")})
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2))
    print(json.dumps({"ok": True, "results": results}, ensure_ascii=False))


if __name__ == "__main__":
    main()
