#!/usr/bin/env python3
"""Build an importable .ics calendar from a small JSON spec.

Usage:
    python3 build_schedule_ics.py spec.json out.ics [--validate]

Minimal spec:
{
  "name": "Timetable",
  "slug": "timetable",
  "timezone": "Asia/Bangkok",
  "start": "2026-11-16",
  "until": "20270331T165959Z",
  "events": [
    {"title": "Wake up", "days": "MO,TU,WE,TH,FR", "start": "06:15", "end": "06:45"},
    {"title": "Sleep", "days": "MO,TU,WE,TH,SU", "start": "22:30", "end": "06:15",
     "desc": "screens off", "alarm": 15},
    {"title": "Exam", "days": "2026-12-14", "start": "09:00", "end": "12:00"}
  ]
}

"days": comma-separated weekday codes (MO,TU,WE,TH,FR,SA,SU) -> weekly RRULE;
        a single YYYY-MM-DD -> one-off event on that date.
DTSTART is the first matching weekday on/after "start".
"end" earlier than "start" is treated as crossing midnight.
"""

import json
import sys
from datetime import date, datetime, timedelta, timezone

DAYS = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]
# Fixed-offset zones only; add more as needed. Unknown zone -> offset must be in the spec.
TZ_OFFSETS = {"Asia/Bangkok": "+0700", "Asia/Vientiane": "+0700", "Asia/Singapore": "+0800"}


def esc(text):
    return (str(text).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
            .replace("\r", "").replace("\n", "\\n"))


def parse_hm(value):
    hours, minutes = value.split(":")
    return int(hours), int(minutes)


def first_occurrence(start_day, codes):
    for offset in range(7):
        day = start_day + timedelta(days=offset)
        if DAYS[day.weekday()] in codes:
            return day
    raise ValueError("no weekday matched: %s" % codes)


def build(spec):
    tz = spec.get("timezone", "Asia/Bangkok")
    offset = spec.get("offset") or TZ_OFFSETS.get(tz)
    if not offset:
        raise SystemExit("unknown timezone %r: pass \"offset\": \"+0700\" in the spec" % tz)
    start_day = datetime.strptime(spec["start"], "%Y-%m-%d").date()
    until = spec.get("until")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    slug = spec.get("slug", "sched")

    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Hermes//Schedule//EN",
        "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
        "X-WR-CALNAME:" + esc(spec.get("name", "Schedule")),
        "X-WR-TIMEZONE:" + tz,
        "BEGIN:VTIMEZONE", "TZID:" + tz, "BEGIN:STANDARD",
        "DTSTART:19700101T000000", "TZOFFSETFROM:" + offset, "TZOFFSETTO:" + offset,
        "TZNAME:" + tz.split("/")[-1], "END:STANDARD", "END:VTIMEZONE",
    ]

    for index, ev in enumerate(spec["events"], 1):
        title = ev["title"]
        days = ev.get("days", spec["start"]).strip()
        start_h, start_m = parse_hm(ev["start"])
        end_h, end_m = parse_hm(ev["end"])

        if days[:1].isdigit():
            day = datetime.strptime(days, "%Y-%m-%d").date()
            rrule = None
        else:
            codes = [c.strip().upper() for c in days.split(",") if c.strip()]
            bad = [c for c in codes if c not in DAYS]
            if bad:
                raise SystemExit("bad weekday codes %s in %r" % (bad, title))
            day = first_occurrence(start_day, codes)
            rrule = "FREQ=WEEKLY;BYDAY=" + ",".join(codes)
            if until:
                rrule += ";UNTIL=" + until

        dt_start = datetime(day.year, day.month, day.day, start_h, start_m)
        dt_end = datetime(day.year, day.month, day.day, end_h, end_m)
        if dt_end <= dt_start:                      # crosses midnight
            dt_end += timedelta(days=1)

        lines += [
            "BEGIN:VEVENT",
            "UID:hermes-%s-%03d@local" % (slug, index),
            "DTSTAMP:" + stamp,
            "DTSTART;TZID=%s:%s" % (tz, dt_start.strftime("%Y%m%dT%H%M%S")),
            "DTEND;TZID=%s:%s" % (tz, dt_end.strftime("%Y%m%dT%H%M%S")),
            "SUMMARY:" + esc(title),
        ]
        if ev.get("desc"):
            lines.append("DESCRIPTION:" + esc(ev["desc"]))
        if rrule:
            lines.append("RRULE:" + rrule)
        lines += [
            "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + esc(title),
            "TRIGGER:-PT%dM" % int(ev.get("alarm", 10)), "END:VALARM",
            "END:VEVENT",
        ]

    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n", index


def validate(path, expected):
    try:
        from icalendar import Calendar
    except ImportError:
        return "SKIPPED parse check (pip install icalendar) — run it, do not ship unvalidated"
    with open(path, encoding="utf-8") as handle:
        calendar = Calendar.from_ical(handle.read())
    events = [c for c in calendar.walk() if c.name == "VEVENT"]
    incomplete = [e for e in events
                  if not (e.get("dtstart") and e.get("dtend") and e.get("summary") and e.get("uid"))]
    report = "parsed %d VEVENT (expected %d), incomplete %d" % (len(events), expected, len(incomplete))
    if len(events) != expected or incomplete:
        raise SystemExit("VALIDATION FAILED: " + report)
    return "OK: " + report


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        raise SystemExit(2)
    with open(sys.argv[1], encoding="utf-8") as handle:
        spec = json.load(handle)
    ics, count = build(spec)
    with open(sys.argv[2], "w", encoding="utf-8", newline="") as handle:
        handle.write(ics)
    print("wrote %s (%d events, %d bytes)" % (sys.argv[2], count, len(ics)))
    if "--validate" in sys.argv:
        print(validate(sys.argv[2], count))
