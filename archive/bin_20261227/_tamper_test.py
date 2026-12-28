#!/usr/bin/env python3
"""_tamper_test.py — ทดสอบว่า executor ปฏิเสธสคริปต์ที่ถูกแก้ (hash pinning) แล้วคืนค่ากลับ"""
import base64
import json
import subprocess

HOST = "root@172.17.0.1"
OPTS = ["-o", "StrictHostKeyChecking=no", "-o", "BatchMode=yes"]
SCRIPT = "order_score.py"
PATH = f"/root/hermes_shared/bin/{SCRIPT}"


def call(req: dict) -> dict:
    r = subprocess.run(["ssh", *OPTS, HOST, json.dumps(req, ensure_ascii=False)],
                       capture_output=True, text=True, timeout=120)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"ok": False, "raw": (r.stdout or r.stderr)[:200]}


orig = call({"op": "read", "args": {"path": PATH}})
if not orig.get("ok"):
    raise SystemExit("อ่านต้นฉบับไม่ได้: " + json.dumps(orig, ensure_ascii=False)[:160])
content = orig["content"]
print(f"1) อ่านต้นฉบับได้ {len(content)} ตัวอักษร")

tampered = content + "\n# tampered by test\n"
r = call({"op": "put", "args": {"path": PATH,
                                "content_b64": base64.b64encode(tampered.encode()).decode()}})
print("2) เขียนทับ (tamper):", r.get("ok"), r.get("error", ""))

r = call({"op": "run", "args": {"script": SCRIPT, "argv": []}})
blocked = (not r.get("ok")) and "hash mismatch" in str(r.get("error", ""))
print("3) รันสคริปต์ที่ถูกแก้ →", "BLOCKED ✅" if blocked else f"ALLOWED ❌ {r}")

restore = call({"op": "put", "args": {"path": PATH,
                                      "content_b64": base64.b64encode(content.encode()).decode()}})
print("4) คืนต้นฉบับ:", restore.get("ok"), restore.get("error", ""))

r = call({"op": "run", "args": {"script": SCRIPT, "argv": ["--help"]}})
print("5) รันหลังคืนค่า → ok=", r.get("ok"), "code=", r.get("code"), str(r.get("error") or "")[:60])
print("\nสรุป:", "PASS" if blocked and restore.get("ok") else "FAIL")
