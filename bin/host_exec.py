#!/usr/bin/env python3
"""host_exec.py — executor เดียวที่ agent เรียกได้ผ่าน ssh (forced command)

ติดตั้งที่ /usr/local/sbin/host_exec.py (chown root:root, chmod 500)
รับคำขอจาก SSH_ORIGINAL_COMMAND เป็น JSON: {"op": "...", "args": {...}}

op ที่อนุญาต:
  ping                          → {"ok": true}
  status                        → df / uptime / date / plugins list (คำสั่งตายตัว)
  read   {path}                 → อ่านไฟล์ใต้ /root/hermes_shared เท่านั้น
  put    {path, content_b64}    → เขียนไฟล์ใต้ /root/hermes_shared/<sub>/ (นามสกุลจำกัด, <=256KB)
  run    {script, argv[]}       → รันเฉพาะสคริปต์ที่ hash ตรง manifest

ห้าม: shell ผ่าน, path traversal, แตะ .env/.ssh/config.yaml
log: /var/log/host_exec.log
"""
import base64
import hashlib
import json
import os
import pwd
import subprocess
import sys
import time
from pathlib import Path

BASE = Path("/root/hermes_shared")
MANIFEST = Path("/usr/local/sbin/host_exec.manifest")
LOG = Path("/var/log/host_exec.log")
MAX_INPUT = 64 * 1024
MAX_PUT = 256 * 1024
ALLOW_EXT = {".md", ".json", ".txt", ".py", ".csv", ".log"}
DENY_PARTS = {".env", ".ssh", "config.yaml", "authorized_keys", "id_rsa"}
STATUS_CMDS = {
    "disk": ["df", "-h", "/"],
    "uptime": ["uptime"],
    "date": ["date"],
    "plugins": ["hermes", "plugins", "capabilities"],
    "guard": ["python3", "/root/hermes_shared/bin/guard_watchdog.py"],
}


def log(op, detail, result):
    try:
        who = pwd.getpwuid(os.getuid()).pw_name
        with LOG.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({
                "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "uid": os.getuid(), "user": who,
                "op": op, "detail": detail, "result": result,
            }, ensure_ascii=False) + "\n")
    except Exception:
        pass


def fail(op, detail, msg):
    log(op, detail, "deny:" + msg)
    print(json.dumps({"ok": False, "error": msg}, ensure_ascii=False))
    return 1


def safe_path(raw: str, must_ext: bool = False) -> Path:
    p = Path(raw)
    if not p.is_absolute():
        raise ValueError("path must be absolute")
    rp = p.resolve()
    if not str(rp).startswith(str(BASE) + os.sep):
        raise ValueError("path outside /root/hermes_shared")
    if any(part in DENY_PARTS for part in rp.parts):
        raise ValueError("path blocked")
    if must_ext and rp.suffix.lower() not in ALLOW_EXT:
        raise ValueError(f"extension not allowed: {rp.suffix}")
    return rp


def op_ping(_):
    return {"ok": True, "exec": "host_exec", "version": 1}


def op_status(args):
    key = args.get("what", "disk")
    cmd = STATUS_CMDS.get(key)
    if not cmd:
        raise ValueError(f"status kind not allowed: {key}")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    return {"ok": r.returncode == 0, "out": (r.stdout or r.stderr)[:4000]}


def op_read(args):
    p = safe_path(args.get("path", ""))
    if not p.exists():
        raise ValueError("not found")
    if p.stat().st_size > 512 * 1024:
        raise ValueError("file too large")
    return {"ok": True, "content": p.read_text(encoding="utf-8", errors="replace")[:200_000]}


def op_put(args):
    p = safe_path(args.get("path", ""), must_ext=True)
    data = base64.b64decode(args.get("content_b64", ""))
    if len(data) > MAX_PUT:
        raise ValueError("content too large")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return {"ok": True, "path": str(p), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()[:16]}


def op_run(args):
    name = str(args.get("script", ""))
    script = BASE / "bin" / name
    if not script.is_file():
        raise ValueError("script not found in /root/hermes_shared/bin")
    if not MANIFEST.is_file():
        raise ValueError("manifest missing")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    want = manifest.get(name)
    if not want:
        raise ValueError(f"script not in manifest: {name}")
    got = hashlib.sha256(script.read_bytes()).hexdigest()
    if got != want:
        raise ValueError("script hash mismatch (tampered)")
    argv = args.get("argv") or []
    if not isinstance(argv, list) or any(not isinstance(a, str) for a in argv):
        raise ValueError("argv must be list of strings")
    if len(argv) > 12:
        raise ValueError("too many args")
    r = subprocess.run([sys.executable, str(script), *argv],
                       capture_output=True, text=True, timeout=600, cwd=str(BASE))
    return {"ok": r.returncode == 0, "code": r.returncode,
            "out": (r.stdout or "")[-20000:], "err": (r.stderr or "")[-4000:]}


def op_post(args):
    """โพสต์ข้อความเข้า Discord โดย executor อ่าน token เอง (ไม่คืนค่า token ให้ agent)"""
    import urllib.request
    channel = str(args.get("channel", ""))
    if not channel.isdigit() or len(channel) < 15:
        raise ValueError("bad channel")
    content = str(args.get("content", ""))[:1900]
    if not content.strip():
        raise ValueError("empty content")
    tok = ""
    for line in Path("/root/.hermes/.env").read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("DISCORD_BOT_TOKEN="):
            tok = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not tok:
        raise ValueError("token missing")
    body = json.dumps({"content": content, "allowed_mentions": {"parse": []}}).encode()
    req = urllib.request.Request(
        f"https://discord.com/api/v10/channels/{channel}/messages", data=body,
        headers={"Authorization": "Bot " + tok, "Content-Type": "application/json",
                 "User-Agent": "DiscordBot (https://example.org, 1.0)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read().decode())
    return {"ok": True, "message_id": d.get("id")}


OPS = {"ping": op_ping, "status": op_status, "read": op_read, "put": op_put,
       "run": op_run, "post": op_post}

def main():
    raw = os.environ.get("SSH_ORIGINAL_COMMAND", "")
    if not raw.strip():
        print(json.dumps({"ok": False, "error": "no command", "ops": sorted(OPS)}))
        return 0
    if len(raw) > MAX_INPUT:
        return fail("?", "", "input too large")
    try:
        req = json.loads(raw)
        op = req.get("op", "")
        args = req.get("args") or {}
    except Exception:
        return fail("?", raw[:80], "bad json")
    fn = OPS.get(op)
    if not fn:
        return fail(op, "", f"op not allowed: {op}")
    try:
        out = fn(args)
        log(op, json.dumps(args, ensure_ascii=False)[:300], "ok")
        print(json.dumps(out, ensure_ascii=False))
        return 0
    except Exception as e:
        return fail(op, json.dumps(args, ensure_ascii=False)[:200], f"{type(e).__name__}: {e}")


if __name__ == "__main__":
    sys.exit(main())
