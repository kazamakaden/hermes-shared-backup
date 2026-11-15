#!/usr/bin/env python3
"""_push_watchdog.py — ส่ง guard_watchdog.py เวอร์ชันใหม่ขึ้น host ผ่าน executor (op=put)"""
import base64, json, pathlib, subprocess

HOST = "root@172.17.0.1"
OPTS = ["-o", "StrictHostKeyChecking=no", "-o", "BatchMode=yes"]
SRC = pathlib.Path("/shared/bin/guard_watchdog.py")
DST = "/root/hermes_shared/bin/guard_watchdog.py"

data = SRC.read_bytes()
req = {"op": "put", "args": {"path": DST, "content_b64": base64.b64encode(data).decode()}}
r = subprocess.run(["ssh", *OPTS, HOST, json.dumps(req)], capture_output=True, text=True, timeout=120)
out = (r.stdout or "").strip().splitlines()
print("put:", out[-1] if out else r.stderr[:200])

# ลองรัน — จะถูกปฏิเสธถ้า hash ไม่ตรง manifest (คาดไว้ เพราะเพิ่งแก้ไฟล์)
req2 = {"op": "run", "args": {"script": "guard_watchdog.py"}}
r2 = subprocess.run(["ssh", *OPTS, HOST, json.dumps(req2)], capture_output=True, text=True, timeout=120)
print("run:", (r2.stdout or "").strip()[:160])
print("\n→ ต้องให้ Kamin รัน: python3 /root/hermes_shared/bin/install_host_exec.py  (เพื่อ pin hash ใหม่)")
