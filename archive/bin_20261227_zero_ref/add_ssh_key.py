#!/usr/bin/env python3
"""add_ssh_key.py — เพิ่มกุญแจ SSH เข้าเครื่องนี้ (สำหรับกรณี Web Console พิมพ์/วางไม่ได้)

ใช้จาก console/VNC ของผู้ให้บริการ (พิมพ์สั้น ๆ):
    python3 /root/hermes_shared/bin/add_ssh_key.py https://paste.rs/AbCd
    python3 /root/hermes_shared/bin/add_ssh_key.py --user ubuntu https://paste.rs/AbCd
    python3 /root/hermes_shared/bin/add_ssh_key.py --dry-run https://paste.rs/AbCd

รับได้ทั้ง URL ที่มีข้อความ public key และตัวข้อความ key ตรง ๆ (ต้องอยู่ในเครื่องหมายคำพูด)
ตรวจรูปแบบก่อนเขียนเสมอ: ต้องขึ้นต้นด้วย ssh- / ecdsa- / sk-ssh- และมี 1 บรรทัด
"""
import argparse, pathlib, re, sys, urllib.request

VALID = ("ssh-ed25519", "ssh-rsa", "ecdsa-sha2-nistp256", "ecdsa-sha2-nistp384",
         "ecdsa-sha2-nistp521", "sk-ssh-ed25519@openssh.com", "sk-ecdsa-sha2-nistp256@openssh.com")


def fetch(src, timeout=20):
    if src.startswith(("http://", "https://")):
        req = urllib.request.Request(src, headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", "replace")
    return src


def parse(text):
    keys = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[0] in VALID and len(line) < 2000:
            keys.append(" ".join(parts[:2]) + (" " + " ".join(parts[2:]) if len(parts) > 2 else ""))
    return keys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source", help="URL หรือข้อความ public key")
    ap.add_argument("--user", default="root", help="root (ค่าเริ่มต้น) หรือ ubuntu")
    ap.add_argument("--target", default="", help="เขียนไฟล์นี้แทน (ใช้ทดสอบ)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    try:
        text = fetch(a.source)
    except Exception as exc:                                  # noqa: BLE001
        print(f"ดึงคีย์ไม่ได้: {str(exc)[:160]}", file=sys.stderr)
        return 2
    keys = parse(text)
    if not keys:
        print("ไม่พบ public key ที่ถูกรูปแบบในข้อมูลนั้น (ต้องขึ้นต้น ssh-ed25519 / ssh-rsa ...)", file=sys.stderr)
        print(f"ตัวอย่างที่ได้: {text.strip()[:120]!r}", file=sys.stderr)
        return 3

    home = pathlib.Path("/home") / a.user if a.user != "root" else pathlib.Path("/root")
    target = pathlib.Path(a.target) if a.target else home / ".ssh" / "authorized_keys"
    print(f"พบ {len(keys)} คีย์ · เป้าหมาย: {target}")
    for k in keys:
        print("  " + k[:40] + "…")
    if a.dry_run:
        print("DRY-RUN: ไม่ได้เขียนไฟล์")
        return 0

    target.parent.mkdir(parents=True, exist_ok=True)
    target.parent.chmod(0o700)
    old = target.read_text(encoding="utf-8", errors="replace") if target.is_file() else ""
    new = [k for k in keys if k.split()[1] not in old]
    if not new:
        print("คีย์นี้มีอยู่แล้ว ไม่ต้องเพิ่ม")
    else:
        with target.open("a", encoding="utf-8") as fh:
            if old and not old.endswith("\n"):
                fh.write("\n")
            fh.write("\n".join(new) + "\n")
        print(f"เพิ่มแล้ว {len(new)} คีย์")
    target.chmod(0o600)
    if a.user != "root":
        import pwd
        pw = pwd.getpwnam(a.user)
        for p in (target, target.parent, home):
            try:
                import os
                os.chown(p, pw.pw_uid, pw.pw_gid)
            except Exception:                                  # noqa: BLE001
                pass
        print(f"ตั้งสิทธิ์ให้ user {a.user} แล้ว (ต้องสร้าง user ก่อนถ้ายังไม่มี)")
    print("เสร็จ — ลองเชื่อมต่อด้วย: ssh %s@%s" % (a.user, "IP ของเครื่องนี้"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
