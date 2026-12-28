#!/usr/bin/env python3
"""backup_nightly.py — สำรองข้อมูล: SQLite backup API (safe) -> tar -> AES-256 -> Google Drive (เก็บ 14 สำเนา)
usage: backup_nightly.py [--dry]"""
import json, os, pathlib, secrets, shutil, sqlite3, subprocess, sys, tarfile, time
from datetime import datetime, timedelta, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
G = str(SH / "bin" / "g.sh")
PASSF = SH / ".backup_pass"
STATE = SH / "growth" / "backup_state.json"
TMP = pathlib.Path("/tmp")
TZ = timezone(timedelta(hours=7))
KEEP = 14
DRY = "--dry" in sys.argv


def ps(*args, timeout=300):
    p = subprocess.run(list(args), capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()


def gdrive(*args):
    rc, out, err = ps("bash", G, *args, timeout=180)
    try: return rc, json.loads(out)
    except Exception: return rc, {"_raw": out[:300], "_err": err[:200]}


def sqlite_snapshot(src, dst):
    """สำเนา DB แบบถูกต้องด้วย SQLite backup API (ไม่ raw-tar ไฟล์ที่ถูกเขียนอยู่)"""
    s = sqlite3.connect(f"file:{src}?mode=ro", uri=True, timeout=10)
    d = sqlite3.connect(str(dst))
    with d:
        s.backup(d)
    s.close(); d.close()


def main():
    tag = datetime.now(TZ).strftime("%Y%m%d-%H%M%S")
    if not PASSF.exists():
        PASSF.write_text(secrets.token_hex(24)); PASSF.chmod(0o600)
    # files.db = FTS index ที่สร้างใหม่ได้จาก file_index.py index (ไม่ต้องแบก 9MB ไป Drive)
    dbs = sorted(p for p in (SH / "growth").glob("*.db") if p.name not in ("files.db",))
    other = [SH / "bin", SH / "out" / "CHECK5_REPORT.md", SH / ".notify_token",
             pathlib.Path("/root/.hermes/.env"), pathlib.Path("/root/.hermes/google_token.json"),
             pathlib.Path("/root/.hermes/google_token_udontech.json"),
             pathlib.Path("/root/.hermes/cron/jobs.json"), pathlib.Path("/root/.hermes/config.yaml"),
             pathlib.Path("/root/.hermes/MEMORY.md"), pathlib.Path("/root/.hermes/USER.md"),
             pathlib.Path("/root/.hermes/memories"),
             pathlib.Path("/root/.hermes/gaccounts"),
             pathlib.Path("/root/.hermes/plugins/yolo-guard"),
             pathlib.Path("/root/.hermes/plugins/lang-guard"),
             pathlib.Path("/root/.hermes/agent-hooks"),
             pathlib.Path("/root/.hermes/profiles/mom/config.yaml"),
             pathlib.Path("/root/.hermes/profiles/mom/SOUL.md"),
             pathlib.Path("/root/.hermes/profiles/mom/memories"),
             pathlib.Path("/root/.hermes/skills"),
             pathlib.Path("/root/.hermes/SOUL.md"),
             pathlib.Path("/root/.hermes/AGENTS.md"),
             pathlib.Path("/root/.hermes/auth.json"),
             pathlib.Path("/root/.hermes/profiles/coder/config.yaml"),
             pathlib.Path("/root/.hermes/profiles/coder/SOUL.md"),
             pathlib.Path("/root/.hermes/profiles/coder/memories"),
             pathlib.Path("/root/.hermes/profiles/reviewer/config.yaml"),
             pathlib.Path("/root/.hermes/profiles/reviewer/SOUL.md"),
             pathlib.Path("/root/.hermes/profiles/reviewer/memories"),
             pathlib.Path("/root/.hermes/profiles/writer/config.yaml"),
             pathlib.Path("/root/.hermes/profiles/writer/SOUL.md"),
             pathlib.Path("/root/.hermes/profiles/writer/memories")] + sorted(SH.glob("*.md"))
    other = [p for p in other if p.exists()]
    stage = TMP / f"ka-bk-stage-{tag}"; stage.mkdir(parents=True, exist_ok=True)
    # dump host crontab ลงชุดสำรอง (กู้เครื่องใหม่ได้ครบ)
    try:
        ct = subprocess.run(["crontab", "-l"], capture_output=True, text=True, timeout=15).stdout
        (stage / "crontab.txt").write_text(ct, encoding="utf-8")
    except Exception:
        pass
    tar = TMP / f"ka-backup-{tag}.tar.gz"
    enc = TMP / f"ka-backup-{tag}.tar.gz.enc"
    try:
        with tarfile.open(tar, "w:gz", dereference=True) as tf:
            for p in other:
                tf.add(str(p), arcname=str(p).lstrip("/"))
            ctf = stage / "crontab.txt"
            if ctf.exists():
                tf.add(str(ctf), arcname="root/crontab.txt")
            for db in dbs:
                snap = stage / db.name
                sqlite_snapshot(db, snap)
                tf.add(str(snap), arcname=f"root/hermes_shared/growth/{db.name}")
        rc, out, err = ps("openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-salt", "-pass", f"file:{PASSF}",
                          "-in", str(tar), "-out", str(enc), timeout=600)
        if rc != 0: raise SystemExit("openssl failed: " + err[-300:])
        print(f"packed {len(other)} files + {len(dbs)} sqlite snapshots -> {enc.name} {enc.stat().st_size} bytes")
        if DRY: return 0
        st = json.loads(STATE.read_text()) if STATE.exists() else {}
        fid = st.get("folder_id")
        if not fid:
            rc, res = gdrive("drive", "create-folder", "KaBackups")
            fid = (res or {}).get("id")
            if not fid: raise SystemExit("create-folder failed: " + str(res)[:200])
            STATE.write_text(json.dumps({"folder_id": fid}))
        rc, res = gdrive("drive", "upload", str(enc), "--name", enc.name, "--parent", fid)
        print("upload:", rc, str(res)[:150])
        if rc != 0 or (isinstance(res, dict) and "_err" in res):
            print("BACKUP FAILED: upload ขึ้น Drive ไม่สำเร็จ — สำเนาออนไลน์ไม่อัปเดต")
            return 1
        rc, res = gdrive("drive", "search", "ka-backup-")
        items = res if isinstance(res, list) else []
        items = sorted([x for x in items if str(x.get("name", "")).startswith("ka-backup-")], key=lambda x: x.get("name", ""))
        if not any(enc.name in str(x.get("name", "")) for x in items):
            print("BACKUP FAILED: อัปโหลดแล้วแต่ไม่พบไฟล์บน Drive")
            return 1
        for it in (items[:-KEEP] if len(items) > KEEP else []):
            rc2, _ = gdrive("drive", "delete", it["id"]); print("pruned", it.get("name"), rc2)
        print(f"kept {min(len(items), KEEP)} backups on Drive")
        return 0
    finally:
        shutil.rmtree(stage, ignore_errors=True)
        tar.unlink(missing_ok=True); enc.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
