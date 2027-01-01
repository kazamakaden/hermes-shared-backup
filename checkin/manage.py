#!/usr/bin/env python3
"""Admin CLI for the check-in server. Run on host:
  python3 /root/hermes_shared/checkin/manage.py events
  python3 /root/hermes_shared/checkin/manage.py add-event EV1 "ชื่อกิจกรรม" "2027-01-05 08:00" "2027-01-05 16:00" [lat lng radius_m]
  python3 /root/hermes_shared/checkin/manage.py set-pin 2468
  python3 /root/hermes_shared/checkin/manage.py att [EV1]
"""
import sys, time, sqlite3
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import server as S  # noqa: E402


def parse_local(s):
    # "YYYY-MM-DD HH:MM" interpreted as Asia/Bangkok (+07:00) -> epoch ms
    import calendar
    t = time.strptime(s.strip(), "%Y-%m-%d %H:%M")
    return (calendar.timegm(t) - 7 * 3600) * 1000


def main():
    S.init_db()
    if len(sys.argv) < 2:
        print(__doc__); return
    cmd = sys.argv[1]
    con = S.db()
    if cmd == "events":
        for r in con.execute("SELECT * FROM events"):
            print(r["id"], "|", r["name"], "|", S.fmt(r["start_ms"]), "→", S.fmt(r["end_ms"]),
                  "| active", r["active"], "| geo", r["lat"], r["lng"], r["radius_m"])
    elif cmd == "add-event":
        ev, name, st, en = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
        lat = float(sys.argv[6]) if len(sys.argv) > 6 else 0
        lng = float(sys.argv[7]) if len(sys.argv) > 7 else 0
        rad = float(sys.argv[8]) if len(sys.argv) > 8 else 0
        con.execute("INSERT OR REPLACE INTO events(id,name,start_ms,end_ms,active,lat,lng,radius_m) VALUES(?,?,?,?,1,?,?,?)",
                    (ev, name, parse_local(st), parse_local(en), lat, lng, rad))
        con.commit()
        print("saved", ev, name, S.fmt(parse_local(st)), "→", S.fmt(parse_local(en)), "geo", lat, lng, rad)
    elif cmd == "set-pin":
        con.execute("INSERT OR REPLACE INTO config(k,v) VALUES('screen_pin',?)", (sys.argv[2],))
        con.commit(); print("pin set")
    elif cmd == "import-roster":
        import csv
        path = sys.argv[2]
        n = 0
        with open(path, newline="", encoding="utf-8-sig") as fh:
            rd = csv.reader(fh)
            for row in rd:
                if len(row) < 2 or not row[0].strip():
                    continue
                if row[0].strip() in ("student_id", "รหัส", "รหัสนักศึกษา"):
                    continue
                branch = row[2].strip() if len(row) > 2 else ""
                con.execute("INSERT OR REPLACE INTO roster(student_id,name,branch) VALUES(?,?,?)",
                            (row[0].strip(), row[1].strip(), branch))
                n += 1
        con.commit()
        print("imported", n, "roster rows; total", con.execute("SELECT COUNT(*) c FROM roster").fetchone()[0])
    elif cmd == "roster":
        for r in con.execute("SELECT * FROM roster ORDER BY student_id LIMIT 10"):
            print(r["student_id"], r["name"])
        print("total", con.execute("SELECT COUNT(*) c FROM roster").fetchone()[0])
    elif cmd == "clear-roster":
        con.execute("DELETE FROM roster"); con.commit(); print("roster cleared")
    elif cmd == "flags":
        ev = sys.argv[2] if len(sys.argv) > 2 else None
        q = "SELECT * FROM attendance"; a = ()
        if ev:
            q += " WHERE activity_id=?"; a = (ev,)
        rows = con.execute(q + " ORDER BY ts_ms", a).fetchall()
        bad = 0
        by_dev = {}
        for r in rows:
            by_dev.setdefault(r["device"], set()).add(r["student_id"])
        for r in rows:
            issues = []
            if r["device"] and len(by_dev.get(r["device"], set())) > 1:
                issues.append("device_shared")
            if r["distance_m"] and r["distance_m"].isdigit() and int(r["distance_m"]) > 400:
                issues.append("far_" + r["distance_m"] + "m")
            if issues:
                bad += 1
                print("FLAG", S.fmt(r["ts_ms"]), r["student_id"], r["name"], r["device"], ",".join(issues))
        print("rows", len(rows), "flagged", bad)
    elif cmd == "att":
        q = "SELECT * FROM attendance"
        args = ()
        if len(sys.argv) > 2:
            q += " WHERE activity_id=?"; args = (sys.argv[2],)
        for r in con.execute(q + " ORDER BY ts_ms", args):
            print(S.fmt(r["ts_ms"]), "|", r["activity_id"], "|", r["student_id"], r["name"], r["branch"], "|", r["device"], "| dist", r["distance_m"])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
