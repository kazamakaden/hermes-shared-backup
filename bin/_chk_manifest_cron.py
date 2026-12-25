#!/usr/bin/env python3
import json, pathlib, time

jobs = json.loads(pathlib.Path("/root/.hermes/cron/jobs.json").read_text())
def walk(o):
    if isinstance(o, dict):
        if o.get("id") == "66eaa967b119" or o.get("job_id") == "66eaa967b119":
            return o
        for v in o.values():
            r = walk(v)
            if r: return r
    elif isinstance(o, list):
        for v in o:
            r = walk(v)
            if r: return r
    return None
j = walk(jobs)
print("== job ==")
print(json.dumps(j, ensure_ascii=False, indent=1)[:3000] if j else "not found; keys=" + str(list(jobs)[:10] if isinstance(jobs, dict) else type(jobs)))

p = pathlib.Path("/root/.hermes/cron/output/66eaa967b119/2026-12-25_08-16-14.md")
print("== output md ==")
print(p.read_text(errors="ignore")[:5000])
