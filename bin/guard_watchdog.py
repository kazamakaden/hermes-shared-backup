#!/usr/bin/env python3
"""guard_watchdog.py — ตรวจว่าด่าน yolo-guard + executor ยังทำงานจริง (เงียบถ้าปกติ)

cron no_agent: stdout ว่าง = ไม่แจ้งเตือน · พิมพ์เฉพาะเมื่อมีปัญหา
ตรวจ 6 อย่าง:
  1) approvals.mode = off
  2) plugin yolo-guard enabled + granted tools.override
  3) จำนวนกฎ >= 20
  4) พฤติกรรม hook 6 เคส
  5) **ความสมบูรณ์ของไฟล์สำคัญ** (authorized_keys / host_exec.py / manifest) เทียบ baseline
  6) forced command ยังอยู่ (คีย์ container มี command=)
ทดสอบตัวเอง: HOST_ROOT=/tmp/fakes python3 guard_watchdog.py
"""
import hashlib
import importlib.util
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(os.environ.get("HOST_ROOT", "").strip() or "/")
HERMES = ROOT / "root/.hermes"
CFG = HERMES / "config.yaml"
PLUG = HERMES / "plugins/yolo-guard"
RULES = PLUG / "rules.json"
INIT = PLUG / "__init__.py"
AK = ROOT / "root/.ssh/authorized_keys"
EXEC = ROOT / "usr/local/sbin/host_exec.py"
MANI = ROOT / "usr/local/sbin/host_exec.manifest"
BASE_FILE = ROOT / "root/hermes_shared/.integrity_baseline.json"
problems: list[str] = []


def sha(p: pathlib.Path) -> str:
    try:
        return hashlib.sha256(p.read_bytes()).hexdigest()
    except OSError:
        return "missing"


def check_config():
    try:
        t = CFG.read_text(encoding="utf-8")
    except OSError:
        problems.append(f"อ่าน config ไม่ได้: {CFG}")
        return
    m = re.search(r"^approvals:\s*\n(?:  .*\n)*?  mode:\s*\"?(\w+)\"?\s*$", t, re.M)
    mode = m.group(1) if m else "?"
    if mode != "off":
        problems.append(f"approvals.mode = {mode} (ควรเป็น off)")
    if "yolo-guard" not in t:
        problems.append("yolo-guard ไม่อยู่ใน config")
    if "tools.override" not in t:
        problems.append("ไม่พบ granted_capabilities: [tools.override]")
    if "lang-guard" not in t:
        problems.append("lang-guard ไม่อยู่ใน config หลัก")


def check_profile_routes():
    """ทุกโปรไฟล์ที่ผูกกับ platform route (เช่น mom-LINE) ต้องเปิด yolo-guard เหมือน config หลัก"""
    try:
        t = CFG.read_text(encoding="utf-8")
    except OSError:
        return
    profs = sorted(set(re.findall(r"^\s*profile:\s*([A-Za-z0-9_\-]+)\s*$", t, re.M)))
    for p in profs:
        sc = HERMES / "profiles" / p / "config.yaml"
        if not sc.is_file():
            problems.append(f"profile {p}: ไม่พบ config.yaml")
            continue
        try:
            ct = sc.read_text(encoding="utf-8")
        except OSError:
            problems.append(f"profile {p}: อ่าน config ไม่ได้")
            continue
        if "yolo-guard" not in ct:
            problems.append(f"profile {p} (route): ไม่ได้เปิด yolo-guard")
        pdir = HERMES / "profiles" / p / "plugins"
        for name in ("yolo-guard", "lang-guard"):
            if not (pdir / name).exists():
                problems.append(f"profile {p}: ปลั๊กอิน {name} ไม่มีใน profile/plugins (Hermes จะไม่โหลด)")


def check_rules():
    try:
        d = json.loads(RULES.read_text(encoding="utf-8"))
    except Exception as e:
        problems.append(f"อ่าน rules.json ไม่ได้: {type(e).__name__}")
        return
    if len(d.get("terminal_deny", [])) < 20:
        problems.append(f"กฎเหลือ {len(d.get('terminal_deny', []))} ข้อ (คาด >=20)")


def check_behavior():
    if not INIT.exists():
        problems.append("ไม่พบไฟล์ปลั๊กอิน")
        return
    spec = importlib.util.spec_from_file_location("yg", str(INIT))
    m = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(m)
    except Exception as e:
        problems.append(f"โหลดปลั๊กอินไม่ได้: {type(e).__name__}: {e}")
        return
    H = "/root/hermes_" + "shared"
    R = "rm -" + "rf"
    cases = [
        ("ssh root@172.17.0.1 date", False),
        (f"ssh root@172.17.0.1 '{R} /tmp/x'", True),
        (f"{R} {H}/kb", True),
        (f"echo x > {H}/f.md", True),
        (f"python3 -c \"import shutil; shutil.rmtree('{H}')\"", True),
        ("rm -rf /tmp/scratch", False),
        ("uv pip install edge-tts --python /root/.hermes/tools/python-3.14.9/bin/python3.14", True),
        ("pip install edge-tts --target /root/.hermes/tools/python-3.14.9", True),
    ]
    bad = [c[:50] for c, want in cases if (m.check_terminal(c) is not None) != want]
    if bad:
        problems.append(f"hook ตัดสินผิด {len(bad)} เคส: {bad}")


def check_integrity():
    """เทียบ hash ไฟล์สำคัญกับ baseline — ถ้าไม่มี baseline ให้สร้าง (ยอมรับสภาพปัจจุบัน)"""
    current = {"authorized_keys": sha(AK), "host_exec": sha(EXEC), "manifest": sha(MANI)}
    try:
        base = json.loads(BASE_FILE.read_text(encoding="utf-8"))
    except Exception:
        base = None
    if base is None:
        try:
            BASE_FILE.parent.mkdir(parents=True, exist_ok=True)
            BASE_FILE.write_text(json.dumps(current, indent=1), encoding="utf-8")
        except Exception:
            pass
        return
    changed = [k for k in current if base.get(k) != current[k]]
    if changed:
        problems.append(
            "ไฟล์สำคัญถูกแก้: " + ", ".join(f"{k} ({str(base.get(k))[:8]}→{current[k][:8]})" for k in changed)
            + " · ถ้าพี่เป็นคนแก้ ให้ลบ " + str(BASE_FILE) + " เพื่อตั้ง baseline ใหม่")


def check_forced_command():
    try:
        t = AK.read_text(encoding="utf-8", errors="replace")
    except OSError:
        problems.append("อ่าน authorized_keys ไม่ได้")
        return
    if 'command="/usr/local/sbin/host_exec.py"' not in t:
        problems.append("ไม่พบ forced command ใน authorized_keys (ssh จะกลับมารัน shell ได้)")


def main():
    check_config()
    check_profile_routes()
    check_rules()
    check_behavior()
    check_integrity()
    check_forced_command()
    if not problems:
        return 0
    print(f"⚠️ yolo-guard มีปัญหา — {len(problems)} ข้อ")
    for p in problems:
        print("• " + p)
    print("\nแก้: python3 /root/hermes_shared/bin/host_apply.py")
    print("     python3 /root/hermes_shared/bin/install_host_exec.py (ถ้าเป็นเรื่อง executor)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
