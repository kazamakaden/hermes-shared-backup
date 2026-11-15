#!/usr/bin/env python3
"""db_local.py — แทน supabase MCP: เรียก Supabase Management/REST API ตรง
usage: python3 bin/db_local.py projects
       python3 bin/db_local.py tables <project_ref>
       python3 bin/db_local.py sql <project_ref> "<query>"
ต้องมี SUPABASE_ACCESS_TOKEN ใน /root/.hermes/.env (มีอยู่แล้ว)
หมายเหตุ: โปรเจกต์ plsevkiwvivrqjjuuvgn (AFT nexgen cloud) สถานะ INACTIVE → API จะตอบ error จนกว่าจะปลุก
"""
import json, pathlib, subprocess, sys

def env(k):
    p = pathlib.Path("/root/.hermes/.env")
    if not p.exists():
        return ""
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(k + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""

TOK = env("SUPABASE_ACCESS_TOKEN")

def api(path, method="GET", body=None):
    args = ["curl", "-sS", "--max-time", "30", "-X", method, "https://api.supabase.com" + path,
            "-H", "Authorization: Bearer " + TOK, "-H", "Content-Type: application/json"]
    if body:
        p = pathlib.Path("/tmp/db_body.json"); p.write_text(json.dumps(body), encoding="utf-8")
        args += ["-d", "@" + str(p)]
    r = subprocess.run(args, capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {"raw": (r.stdout or r.stderr)[:300]}

def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    cmd = sys.argv[1]
    if cmd == "projects":
        d = api("/v1/projects")
        if isinstance(d, list):
            for p in d:
                print(f"{p.get('id')} · {p.get('name')} · {p.get('status')} · {p.get('region')}")
        else:
            print(json.dumps(d)[:400])
        return 0
    if cmd == "tables" and len(sys.argv) > 2:
        d = api(f"/v1/projects/{sys.argv[2]}/database/tables")
        print(json.dumps(d, ensure_ascii=False)[:3000]); return 0
    if cmd == "sql" and len(sys.argv) > 3:
        d = api(f"/v1/projects/{sys.argv[2]}/database/query", "POST", {"query": sys.argv[3]})
        print(json.dumps(d, ensure_ascii=False)[:3000]); return 0
    print(__doc__); return 2

if __name__ == "__main__":
    sys.exit(main())
