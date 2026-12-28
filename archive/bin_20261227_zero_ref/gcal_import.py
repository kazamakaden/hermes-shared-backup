#!/usr/bin/env python3
"""gcal_import.py — สร้าง event ใน Google Calendar จาก spec JSON (รองรับ weekly RRULE)
usage: gcal_import.py spec.json [--dry-run]
"""
import json, os, socket, sys
from datetime import date, datetime, timedelta

# บังคับ IPv4 (VPS นี้ค้างที่ IPv6 handshake ไป Google APIs)
_orig = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _orig(*a, **k) if r[0] == socket.AF_INET]

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

TOKEN = os.path.join(os.environ.get("HERMES_HOME", "/root/.hermes"), "google_token.json")
DAYS = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]

def first_occurrence(start_day, codes):
    for off in range(7):
        d = start_day + timedelta(days=off)
        if DAYS[d.weekday()] in codes:
            return d
    raise ValueError("no weekday matched")

def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    dry = "--dry-run" in sys.argv
    creds = Credentials.from_authorized_user_file(TOKEN)
    svc = build("calendar", "v3", credentials=creds, cache_discovery=False)
    start_day = datetime.strptime(spec["start"], "%Y-%m-%d").date()
    until = spec.get("until", "20270331T165959Z")
    tz = spec.get("timezone", "Asia/Bangkok")

    exists = set()
    page = svc.events().list(calendarId="primary", timeMin="2026-11-16T00:00:00+07:00",
                             timeMax="2026-11-23T00:00:00+07:00", singleEvents=False, maxResults=250).execute()
    for ev in page.get("items", []):
        exists.add(ev.get("summary"))

    created = skipped = 0
    for ev in spec["events"]:
        title = ev["title"]
        if title in exists and "--force" not in sys.argv:
            skipped += 1
            continue
        codes = [c.strip().upper() for c in ev["days"].split(",") if c.strip()]
        day = first_occurrence(start_day, codes)
        sh, sm = [int(x) for x in ev["start"].split(":")]
        eh, em = [int(x) for x in ev["end"].split(":")]
        dt_s = datetime(day.year, day.month, day.day, sh, sm)
        dt_e = datetime(day.year, day.month, day.day, eh, em)
        if dt_e <= dt_s:
            dt_e += timedelta(days=1)
        body = {
            "summary": title,
            "description": ev.get("desc", ""),
            "start": {"dateTime": dt_s.strftime("%Y-%m-%dT%H:%M:%S"), "timeZone": tz},
            "end": {"dateTime": dt_e.strftime("%Y-%m-%dT%H:%M:%S"), "timeZone": tz},
            "recurrence": [f"RRULE:FREQ=WEEKLY;BYDAY={','.join(codes)};UNTIL={until}"],
            "reminders": {"useDefault": False,
                          "overrides": [{"method": "popup", "minutes": int(ev.get("alarm", 10))}]},
        }
        if dry:
            print(f"[dry] {title} | {dt_s:%a %H:%M}-{dt_e:%H:%M} | {','.join(codes)}")
            created += 1
            continue
        svc.events().insert(calendarId="primary", body=body).execute()
        created += 1
        exists.add(title)
    print(f"created={created} skipped_existing={skipped}")

if __name__ == "__main__":
    main()
