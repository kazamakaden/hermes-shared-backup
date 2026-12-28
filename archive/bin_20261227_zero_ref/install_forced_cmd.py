#!/usr/bin/env python3
"""install_forced_cmd.py — ขั้น 2 ของ PLAN C: บังคับ ssh ของ container เข้า host_exec เท่านั้น

ทำ:
 1) backup authorized_keys (2 ที่: timestamp + rollback ที่ใช้กู้)
 2) ติด forced command เฉพาะบรรทัดที่เป็นคีย์ของ container (เทียบ fingerprint)
 3) ติด self-check cron ทุก 1 นาที: ถ้า executor ตอบ ping ไม่ได้ → คืน authorized_keys อัตโนมัติ
 4) ทดสอบ executor ในเครื่องทันที; ถ้าไม่ผ่าน → คืนค่าทันที
"""
import hashlib, json, os, pathlib, shutil, subprocess, time

AK = pathlib.Path("/root/.ssh/authorized_keys")
ROLLBACK = pathlib.Path("/root/.ssh/authorized_keys.rollback")
SELF = pathlib.Path("/usr/local/sbin/ssh_selfcheck.sh")
CRON = pathlib.Path("/etc/cron.d/ssh_selfcheck")
CONTAINER_FP = "SHA256:int166pgW96bEta3W0yC4BhZOVQcvWdBdPqshGT/U+k"
FORCE = ('command="/usr/local/sbin/host_exec.py",no-pty,no-port-forwarding,'
         'no-agent-forwarding,no-X11-forwarding ')


def fp_of(line: str) -> str:
    tmp = pathlib.Path("/tmp/_akline.pub")
    tmp.write_text(line + "\n", encoding="utf-8")
    r = subprocess.run(["ssh-keygen", "-lf", str(tmp)], capture_output=True, text=True)
    tmp.unlink(missing_ok=True)
    parts = r.stdout.split()
    return parts[1] if len(parts) > 1 else "?"


def main():
    lines = AK.read_text(encoding="utf-8", errors="replace").splitlines()
    stamp = time.strftime("%Y%m%d-%H%M%S")
    shutil.copy2(AK, AK.with_name(f"authorized_keys.bak-{stamp}"))
    shutil.copy2(AK, ROLLBACK)
    os.chmod(ROLLBACK, 0o600)
    print(f"backup: authorized_keys.bak-{stamp} + rollback")

    out, changed = [], 0
    for line in lines:
        if not line.strip() or line.strip().startswith("#"):
            out.append(line); continue
        if line.startswith("command="):
            out.append(line); continue
        if fp_of(line) == CONTAINER_FP:
            out.append(FORCE + line); changed += 1
        else:
            out.append(line)
    AK.write_text("\n".join(out) + "\n", encoding="utf-8")
    os.chmod(AK, 0o600)
    print(f"ติด forced command: {changed} บรรทัด (คีย์ container)")

    SELF.write_text(
        "#!/bin/sh\n"
        "# self-heal: ถ้า executor ตอบ ping ไม่ได้ ให้คืน authorized_keys\n"
        "OUT=$(SSH_ORIGINAL_COMMAND='{\"op\":\"ping\"}' /usr/bin/python3 /usr/local/sbin/host_exec.py 2>&1)\n"
        "case \"$OUT\" in\n"
        "  *'\"ok\": true'*) exit 0 ;;\n"
        "esac\n"
        "cp -f /root/.ssh/authorized_keys.rollback /root/.ssh/authorized_keys\n"
        "chmod 600 /root/.ssh/authorized_keys\n"
        "logger -t ssh_selfcheck \"executor broken -> authorized_keys restored\"\n"
        "echo \"$(date -Is) restored\" >> /var/log/ssh_selfcheck.log\n", encoding="utf-8")
    os.chmod(SELF, 0o700)
    CRON.write_text("* * * * * root /usr/local/sbin/ssh_selfcheck.sh\n", encoding="utf-8")
    os.chmod(CRON, 0o644)
    print("self-check cron: /etc/cron.d/ssh_selfcheck (ทุก 1 นาที)")

    env = {**os.environ, "SSH_ORIGINAL_COMMAND": json.dumps({"op": "ping"})}
    r = subprocess.run(["python3", "/usr/local/sbin/host_exec.py"], env=env,
                       capture_output=True, text=True, timeout=60)
    ok = '"ok": true' in r.stdout
    print("ทดสอบ executor ในเครื่อง:", "PASS" if ok else "FAIL " + (r.stdout or r.stderr)[:120])
    if not ok:
        shutil.copy2(ROLLBACK, AK)
        os.chmod(AK, 0o600)
        print("คืน authorized_keys แล้ว ( executor ใช้ไม่ได้ )")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
