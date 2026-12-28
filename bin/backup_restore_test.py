#!/usr/bin/env python3
"""backup_restore_test.py — ทดสอบ restore backup ล่าสุดจาก Drive: ดาวน์โหลด -> ถอดรหัส -> แตก -> PRAGMA integrity_check
usage: backup_restore_test.py [--dry]"""
import json, os, pathlib, shutil, sqlite3, subprocess, sys, tarfile, tempfile, time
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
G = str(SH / "bin" / "g.sh")
PASSF = SH / ".backup_pass"
ENVF = pathlib.Path("/root/.hermes/.env")
CH = "1571003475179868270"
DRY = "--dry" in sys.argv


def ps(*args, timeout=300):
    p = subprocess.run(list(args), capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()


def env(k, d=""):
    v = os.environ.get(k, "")
    try:
        for l in ENVF.read_text(errors="replace").splitlines():
            if l.startswith(k + "="): v = l.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError: pass
    return v or d


def notify(msg):
    try:
        import requests
        requests.post(f"https://discord.com/api/v10/channels/{CH}/messages",
                      headers={"Authorization": "Bot " + env("DISCORD_BOT_TOKEN")},
                      json={"content": msg[:1900], "allowed_mentions": {"parse": []}}, timeout=15)
    except Exception:
        pass


def fail(msg):
    print("FAIL:", msg)
    if not DRY:
        notify("❌ restore test FAIL: " + msg[:200])
    return 1


def main():
    import os
    rc, out, _ = ps("bash", G, "drive", "search", "ka-backup-")
    try: items = [x for x in json.loads(out) if str(x.get("name", "")).startswith("ka-backup-")]
    except Exception: items = []
    if not items:
        return fail("no backup found on Drive")
    latest = sorted(items, key=lambda x: x.get("name", ""))[-1]
    work = pathlib.Path(tempfile.mkdtemp(prefix="ka_restore_"))
    try:
        enc = work / "b.enc"
        rc, out, err = ps("bash", G, "drive", "download", latest["id"], "--output", str(enc))
        if not enc.exists(): return fail("download " + (out[:200] + err[:200]).strip())
        tar = work / "b.tar.gz"
        rc, out, err = ps("openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-pass", f"file:{PASSF}",
                          "-in", str(enc), "-out", str(tar))
        if rc != 0: return fail("decrypt " + err[:200])
        x = work / "x"; x.mkdir()
        with tarfile.open(tar) as tf:
            tf.extractall(x, filter="data")
        dbs = sorted(x.rglob("*.db"))
        bad = []
        files = {str(q.relative_to(x)) for q in x.rglob("*")}
        need = ["root/crontab.txt", "root/.hermes/plugins/yolo-guard", "root/.hermes/plugins/lang-guard",
                "root/.hermes/profiles/mom/config.yaml", "root/.hermes/skills", "root/.hermes/gaccounts",
                "root/.hermes/SOUL.md", "root/.hermes/auth.json",
                "root/.hermes/profiles/coder/config.yaml", "root/.hermes/profiles/writer/memories"]
        missing = [n for n in need if not any(f == n or f.startswith(n + "/") for f in files)]
        if missing:
            print("ขาดไฟล์สำคัญ:", ", ".join(missing))
            bad += ["missing:" + m.split("/")[-1] for m in missing]
        for db in dbs:
            c = sqlite3.connect(str(db))
            r = c.execute("PRAGMA integrity_check").fetchone()[0]
            n = c.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
            c.close()
            ok = (r == "ok")
            print(f"{db.name}: {r} (tables {n})")
            if not ok: bad.append(db.name)
        msg = (f"🧪 **restore test** {latest['name']} → {'✅ ผ่าน' if not bad else '❌ FAIL ' + ','.join(bad)} "
               f"({len(dbs)} DB, {sum(1 for _ in x.rglob('*') if _.is_file())} files)")
        print(msg.replace("**", ""))
        if DRY: return 0
        notify(msg)
        return 0 if not bad else 1
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
