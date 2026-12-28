#!/usr/bin/env python3
"""_integrity_test.py — ทดสอบว่า watchdog ตรวจการแก้ไฟล์สำคัญได้จริง
ลำดับ: run (สร้าง baseline) → read baseline → put baseline ปลอม → run (ต้องเตือน) → คืน baseline → run (ต้องเงียบ)
"""
import base64
import json
import subprocess

HOST = "root@172.17.0.1"
OPTS = ["-o", "StrictHostKeyChecking=no", "-o", "BatchMode=yes"]
BASE = "/root/hermes_shared/.integrity_baseline.json"


def call(req: dict) -> dict:
    r = subprocess.run(["ssh", *OPTS, HOST, json.dumps(req, ensure_ascii=False)],
                       capture_output=True, text=True, timeout=180)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"ok": False, "raw": (r.stdout or r.stderr)[:200]}


print("1) รัน watchdog (สร้าง baseline):", end=" ")
r = call({"op": "run", "args": {"script": "guard_watchdog.py"}})
print("ok=", r.get("ok"), "code=", r.get("code"), "out=", (r.get("out") or "")[:80])

print("2) อ่าน baseline:", end=" ")
b = call({"op": "read", "args": {"path": BASE}})
if not b.get("ok"):
    raise SystemExit("อ่าน baseline ไม่ได้: " + json.dumps(b)[:160])
orig_text = b["content"]
base = json.loads(orig_text)
print(list(base.keys()), "→", {k: str(v)[:8] for k, v in base.items()})

print("3) เขียน baseline ปลอม (แก้ hash authorized_keys):", end=" ")
fake = dict(base)
fake["authorized_keys"] = "0" * 64
r = call({"op": "put", "args": {"path": BASE,
                                "content_b64": base64.b64encode(json.dumps(fake, indent=1).encode()).decode()}})
print(r.get("ok"), r.get("error", ""))

print("4) รัน watchdog (ต้องเตือน):", end=" ")
r = call({"op": "run", "args": {"script": "guard_watchdog.py"}})
out = r.get("out") or ""
warned = "มีปัญหา" in out and "authorized_keys" in out
print("WARNED ✅" if warned else f"ไม่เตือน ❌ {out[:120]}")

print("5) คืน baseline เดิม:", end=" ")
r = call({"op": "put", "args": {"path": BASE,
                                "content_b64": base64.b64encode(orig_text.encode()).decode()}})
print(r.get("ok"), r.get("error", ""))

print("6) รันซ้ำ (ต้องเงียบ):", end=" ")
r = call({"op": "run", "args": {"script": "guard_watchdog.py"}})
print("SILENT ✅" if r.get("ok") and not (r.get("out") or "").strip() else f"❌ {(r.get('out') or '')[:120]}")
