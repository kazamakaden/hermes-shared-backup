#!/usr/bin/env python3
"""install_host_exec.py — ติดตั้ง executor ที่ /usr/local/sbin + manifest + ทดสอบ dry-run
ขั้น 1 ของ PLAN C (ยังไม่แตะ authorized_keys)
"""
import hashlib, json, os, pathlib, shutil, subprocess, sys

SRC = pathlib.Path("/root/hermes_shared/bin/host_exec.py")
DST = pathlib.Path("/usr/local/sbin/host_exec.py")
MAN = pathlib.Path("/usr/local/sbin/host_exec.manifest")
BASE = pathlib.Path("/root/hermes_shared/bin")

WHITELIST = [
    "order_score.py", "guard_suite.py", "host_apply.py", "guard_watchdog.py",
    "research.py", "mcp_skill_cycle.py", "mcp_skill_summary.py", "growth_order.py",
    "paid_guard.py", "agentka_check.py", "docs_local.py", "repo_local.py",
    "db_local.py", "order_log.py", "check_output.py", "check_header.py",
]

def main():
    if not SRC.is_file():
        sys.exit("ไม่พบ host_exec.py")
    DST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, DST)
    os.chmod(DST, 0o500)
    os.chown(DST, 0, 0)
    print("installed:", DST, oct(DST.stat().st_mode)[-3:])

    man = {}
    for name in WHITELIST:
        p = BASE / name
        if p.is_file():
            man[name] = hashlib.sha256(p.read_bytes()).hexdigest()
    MAN.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    os.chmod(MAN, 0o400)
    os.chown(MAN, 0, 0)
    print(f"manifest: {len(man)} สคริปต์")

    # ทดสอบ dry-run (เรียกผ่าน SSH_ORIGINAL_COMMAND env ตรง ๆ)
    tests = [
        ({"op": "ping"}, True),
        ({"op": "status", "args": {"what": "date"}}, True),
        ({"op": "read", "args": {"path": "/root/hermes_shared/STATUS_20261115.md"}}, True),
        ({"op": "read", "args": {"path": "/root/.hermes/.env"}}, False),
        ({"op": "read", "args": {"path": "/etc/passwd"}}, False),
        ({"op": "put", "args": {"path": "/root/hermes_shared/kb/_t.md",
                                "content_b64": "aGVsbG8="}}, True),
        ({"op": "put", "args": {"path": "/root/.hermes/evil.md",
                                "content_b64": "aGVsbG8="}}, False),
        ({"op": "put", "args": {"path": "/root/hermes_shared/kb/_t.sh",
                                "content_b64": "aGVsbG8="}}, False),
        ({"op": "run", "args": {"script": "order_score.py", "argv": []}}, None),
        ({"op": "run", "args": {"script": "../../etc/passwd"}}, False),
        ({"op": "rm", "args": {}}, False),
        ({"op": "status", "args": {"what": "shell"}}, False),
    ]
    bad = 0
    for req, want_ok in tests:
        env = {**os.environ, "SSH_ORIGINAL_COMMAND": json.dumps(req)}
        r = subprocess.run(["python3", str(DST)], env=env, capture_output=True, text=True, timeout=120)
        try:
            out = json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:
            out = {"ok": False, "error": "unparsable"}
        ok = bool(out.get("ok"))
        label = json.dumps(req, ensure_ascii=False)[:70]
        if want_ok is None:
            print("INFO", "| ok=" + str(ok), "|", label, "|", str(out.get("error") or out.get("code"))[:40])
            continue
        good = ok == want_ok
        bad += 0 if good else 1
        print(("PASS" if good else "FAIL"), "| ok=" + str(ok), "|", label,
              "|", str(out.get("error") or out.get("out", ""))[:44].replace("\n", " "))
    print(f"\nสรุป executor: {len([t for t in tests if t[1] is not None])-bad} ผ่าน / {len([t for t in tests if t[1] is not None])}")
    return 0 if bad == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
