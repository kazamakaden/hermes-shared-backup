#!/usr/bin/env python3
"""QUEUE CLI: add/start/done/block/list/report/aging (stdlib only)."""
import argparse, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
DEFAULT_FILE = "/root/hermes_shared/state/queue.json"
ICT = timezone(timedelta(hours=7))  # เวลาไทย UTC+7
def now_utc(): return datetime.now(timezone.utc)
def iso(dt): return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()
def parse_dt(s):
    d = datetime.fromisoformat(s)
    if d.tzinfo is None: d = d.replace(tzinfo=ICT)  # ไม่มี tz = เวลาไทย
    return d.astimezone(timezone.utc)
def load(path):
    p = Path(path)
    return {"items": []} if not p.exists() else {"items": json.loads(p.read_text("utf-8")).get("items", [])}
def save(path, data):
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
def die(msg, code):
    print(msg, file=sys.stderr); raise SystemExit(code)
def resolve(items, prefix):
    hits = [it for it in items if it["id"].startswith(prefix)]
    if not hits: die(f"ไม่พบ id: {prefix}", 1)
    if len(hits) > 1: die(f"id กำกวม: {prefix} -> {', '.join(x['id'] for x in hits)}", 3)
    return hits[0]
def new_id(items, now):
    day = now.strftime("%Y%m%d")
    seq = max([int(it["id"].split("-")[-1]) for it in items if it["id"].startswith(day + "-")] or [0]) + 1
    return f"{day}-{now.strftime('%H%M')}-{seq:02d}"
def age_min(it, now):
    base = it.get("started") or it.get("created")
    return 0 if not base else max(0, int((now - parse_dt(base)).total_seconds() // 60))
def age_txt(m): return f"{m // 60}h" if m >= 60 else f"{m}m"
def cmd_add(a):
    data, now = load(a.file), now_utc()
    it = {"id": new_id(data["items"], now.astimezone(ICT)), "title": a.title, "owner": a.owner,
          "status": "backlog", "created": iso(now), "started": None, "finished": None,
          "due": iso(parse_dt(a.due)) if a.due else None, "est_min": a.est, "actual_min": None,
          "order_file": a.order, "note": ""}
    data["items"].append(it); save(a.file, data); print(it["id"])
def cmd_start(a):
    data = load(a.file); it = resolve(data["items"], a.id)
    doing = [x for x in data["items"] if x["status"] == "doing" and x["id"] != it["id"]]
    if doing and not a.allow_multi: die(f"WIP=1: ปิด {doing[0]['id']} ก่อน", 2)
    it["status"], it["started"] = "doing", iso(now_utc())
    save(a.file, data); print(f"start {it['id']}")
def cmd_done(a):
    data, now = load(a.file), now_utc(); it = resolve(data["items"], a.id)
    it["status"], it["finished"] = "done", iso(now)
    it["actual_min"] = a.min if a.min is not None else age_min(it, now)
    save(a.file, data); print(f"done {it['id']} ({it['actual_min']}m)")
def cmd_block(a):
    data = load(a.file); it = resolve(data["items"], a.id)
    it["status"], it["note"] = "blocked", a.note
    save(a.file, data); print(f"blocked {it['id']}")
def cmd_list(a):
    data = load(a.file)
    print("id | status | owner | est | actual | created | title")
    for it in data["items"]:
        if a.status and it["status"] != a.status: continue
        cr = parse_dt(it["created"]).astimezone(ICT).strftime("%d/%m")
        est = "-" if it.get("est_min") is None else str(it["est_min"])
        act = "-" if it.get("actual_min") is None else str(it["actual_min"])
        print(f"{it['id']} | {it['status']} | {it['owner']} | {est} | {act} | {cr} | {it['title']}")
def cmd_report(a):
    data, now = load(a.file), now_utc(); items = data["items"]; ict = now.astimezone(ICT)
    cnt = lambda s: sum(1 for x in items if x["status"] == s)
    done_today = sum(1 for x in items if x["status"] == "done" and x.get("finished")
                     and parse_dt(x["finished"]).astimezone(ICT).date() == ict.date())
    lines = [f"QUEUE {ict:%d/%m %H:%M} ICT: doing {cnt('doing')} · backlog {cnt('backlog')} · "
             f"blocked {cnt('blocked')} · done วันนี้ {done_today}"]
    if a.quiet: print(lines[0]); return
    for it in items:
        if it["status"] == "doing":
            est = f"est {it['est_min']}m" if it.get("est_min") is not None else "est -"
            lines.append(f"▶ doing: {it['id']} {it['title']} ({est}, ค้าง {age_txt(age_min(it, now))})")
    overdue = [x for x in items if x.get("due") and x["status"] != "done" and parse_dt(x["due"]) < now]
    if overdue: lines.append("⚠ เกินกำหนด: " + "; ".join(f"{x['id']} {x['title']}" for x in overdue))
    aging = [x for x in items if x["status"] in ("doing", "blocked") and age_min(x, now) > 24 * 60]
    if aging: lines.append("⏱ ค้างเกิน 24h: " + "; ".join(f"{x['id']} {x['title']}" for x in aging))
    if len(lines) == 1: lines.append("ว่าง")
    print("\n".join(lines[:8]))
def cmd_aging(a):
    data, now = load(a.file), now_utc()
    hits = [x for x in data["items"] if x["status"] in ("doing", "blocked") and age_min(x, now) > a.hours * 60]
    for it in hits: print(f"⏱ {it['id']} {it['title']} (ค้าง {age_txt(age_min(it, now))})")
    raise SystemExit(1 if hits else 0)
def main():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--file", default=argparse.SUPPRESS, help="path state/queue.json")
    ap = argparse.ArgumentParser(description="QUEUE CLI")
    ap.add_argument("--file", default=DEFAULT_FILE)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add", parents=[common]); p.add_argument("title")
    p.add_argument("--owner", default="agentka"); p.add_argument("--est", type=int)
    p.add_argument("--due"); p.add_argument("--order"); p.set_defaults(fn=cmd_add)
    p = sub.add_parser("start", parents=[common]); p.add_argument("id")
    p.add_argument("--allow-multi", action="store_true"); p.set_defaults(fn=cmd_start)
    p = sub.add_parser("done", parents=[common]); p.add_argument("id")
    p.add_argument("--min", type=int); p.set_defaults(fn=cmd_done)
    p = sub.add_parser("block", parents=[common]); p.add_argument("id")
    p.add_argument("--note", required=True); p.set_defaults(fn=cmd_block)
    p = sub.add_parser("list", parents=[common]); p.add_argument("--status"); p.set_defaults(fn=cmd_list)
    p = sub.add_parser("report", parents=[common]); p.add_argument("--quiet", action="store_true")
    p.set_defaults(fn=cmd_report)
    p = sub.add_parser("aging", parents=[common]); p.add_argument("--hours", type=int, default=24)
    p.set_defaults(fn=cmd_aging)
    a = ap.parse_args(); a.fn(a)
if __name__ == "__main__":
    main()
