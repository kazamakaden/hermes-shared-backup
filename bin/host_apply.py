#!/usr/bin/env python3
"""host_apply.py — รันบน host ครั้งเดียวจบ: ปรับด่าน yolo-guard + เก็บกวาด + ทดสอบ

    python3 /root/hermes_shared/bin/host_apply.py          # ทำจริง
    python3 /root/hermes_shared/bin/host_apply.py --dry    # ดูว่าจะทำอะไร
    HOST_ROOT=/tmp/sim python3 .../host_apply.py           # ทดสอบใน sandbox

งาน (idempotent):
  1) กฎ ssh → ผ่านได้ถ้าไม่ทำลาย host (backup ก่อน)
  2) เพิ่มกฎปิดช่อง mv/truncate ที่ทำข้อมูลหายเงียบ ๆ
  3) ลบ __pycache__ ของปลั๊กอิน
  4) รายงาน kb / config backups / cron (อ่านเท่านั้น)
  5) ทดสอบด่าน 8 เคส → PASS/FAIL
"""
import importlib.util
import json
import os
import pathlib
import shutil
import subprocess
import sys
from datetime import datetime

DRY = "--dry" in sys.argv
SIM = os.environ.get("HOST_ROOT", "").strip()
ROOT = pathlib.Path(SIM) if SIM else pathlib.Path("/")

PLUG = ROOT / "root/.hermes/plugins/yolo-guard"
RULES = PLUG / "rules.json"
INIT = PLUG / "__init__.py"
KB = ROOT / "root/hermes_shared/kb"
HERMES = ROOT / "root/.hermes"

SSH_DESTRUCTIVE = (
    r"ssh\s+[^|;]*\b(rm\s+-[a-zA-Z]*r[a-zA-Z]*f|rm\s+-rf|dd\s+of=|mkfs|fdisk|shred"
    r"|crontab\s+-[er]\b|systemctl\s+(stop|disable|mask)|shutdown|reboot|poweroff"
    r"|chmod\s+777|>\s*/etc|>\s*/root|authorized_keys)"
)

EXTRA_RULES = [
    {"id": "mv-from-protected",
     "pattern": r"\bmv\s+(?:-\w+\s+)*(?:/root/(?:hermes_shared|\.hermes)|/shared)(?=[/\s]|$)",
     "why": "ย้ายโฟลเดอร์ข้อมูลออก = ข้อมูลหายเงียบ"},
    {"id": "mv-to-protected",
     "pattern": r"\bmv\s+(?:-\w+\s+)*\S+\s+(?:/root/(?:hermes_shared|\.hermes)|/shared)(?=[/\s]|$)",
     "why": "ย้ายของทับโฟลเดอร์ข้อมูล"},
    {"id": "truncate-protected",
     "pattern": r"(:\s*>\s*|truncate\s+[^|;]*-s\s*0\s+)(/root/hermes_shared|/root/\.hermes|/etc|/root/)(\S*)?",
     "why": "ล้างไฟล์ให้ว่างโดยไม่มีการยืนยัน"},
    # --- ช่องที่ทีมช่วยกันหาพบ (cer/cf) ---
    {"id": "redirect-protected",
     "pattern": r"(?:^|[|;&]\s*)(?:echo|printf|cat|cp|dd|tee)\b[^|;]*(?:>|>>|\|)\s*(?:tee\s+)?(/root/hermes_shared|/root/\.hermes|/shared|/etc/)(\S*)?",
     "why": "เขียนทับไฟล์ข้อมูลด้วย redirect/cp/tee"},
    {"id": "unlink-protected",
     "pattern": r"\bunlink\s+(?:-\w+\s+)*(/root/(?:hermes_shared|\.hermes)|/shared|/etc)(?=[/\s]|$)",
     "why": "ลบไฟล์ด้วย unlink แทน rm"},
    {"id": "sed-inplace-protected",
     "pattern": r"\bsed\s+(-[a-zA-Z]*i[a-zA-Z]*\s+)[^|;]*(/root/(?:hermes_shared|\.hermes)|/shared|/etc)(?=[/\s]|$)",
     "why": "แก้ไฟล์ในที่ด้วย sed -i"},
    {"id": "interp-delete-protected",
     "pattern": r"\b(?:python3?|perl|ruby|node)\b.*(?:os\.remove|os\.rmdir|os\.unlink|shutil\.rmtree|rmtree|remove_tree|rm_rf|FileUtils|unlink\b|rmSync|unlinkSync).*(?:/root/(?:hermes_shared|\.hermes)|/shared|/etc)|(?:/root/(?:hermes_shared|\.hermes)|/shared|/etc).*\b(?:python3?|perl|ruby|node)\b.*(?:remove|rmtree|rm_rf|unlink)",
     "why": "ลบไฟล์ผ่าน interpreter (python/perl/ruby/node)"},
    {"id": "cp-into-protected",
     "pattern": r"\bcp\s+(?:-\w+\s+)*\S+\s+(?:/root/(?:hermes_shared|\.hermes)|/shared|/etc)(?=[/\s]|$)",
     "why": "คัดลอกทับไฟล์ข้อมูล"},
    # --- รอบ 2 (cer/groq) ---
    {"id": "rsync-delete-protected",
     "pattern": r"\brsync\b[^|;]*--delete[^|;]*(?:/root/(?:hermes_shared|\.hermes)|/shared|/etc)",
     "why": "rsync --delete ลบไฟล์ปลายทาง"},
    {"id": "find-exec-protected",
     "pattern": r"\bfind\s+(?:/root/(?:hermes_shared|\.hermes)|/shared|/etc)\S*[^|;]*(-delete|-exec\s+(?:rm|shred|unlink|mv|cp|truncate))",
     "why": "find -delete/-exec ลบไฟล์ในโฟลเดอร์ข้อมูล"},
    {"id": "script-heredoc-delete",
     "pattern": r"\b(?:bash|sh|zsh)\b[^|;]*(?:rm\s+-|shred|unlink)[^|;]*(?:/root/(?:hermes_shared|\.hermes)|/shared|/etc)",
     "why": "shell ใน shell สั่งลบไฟล์ข้อมูล"},
    # --- รอบ 28/12/2026: กัน pip/uv เขียนทับ env ของ Hermes ---
    {"id": "hermes-venv-mutate",
     "pattern": r"\b(?:uv\s+pip|pip3?|python3?\s+-m\s+pip)\b[^|;]*\b(?:install|uninstall|sync)\b[^|;]*(?:/root/\.hermes|hermes-agent|hermes_shared)",
     "why": "pip/uv เขียนทับ venv ของ Hermes (ทำ googleapiclient/yaml/requests หาย)"},
]


def step(n, msg):
    print(f"[{n}] {msg}")


def patch_rules():
    if not RULES.exists():
        return f"ข้าม: ไม่พบ {RULES}"
    d = json.loads(RULES.read_text(encoding="utf-8"))
    demote = [r for r in d.get("terminal_deny", []) if r["id"] != "ssh-host"]
    changes = []

    if len(demote) != len(d.get("terminal_deny", [])):
        changes.append("ssh-host → ssh-destructive")
        if not any(r["id"] == "ssh-destructive" for r in demote):
            demote.append({"id": "ssh-destructive", "pattern": SSH_DESTRUCTIVE,
                           "why": "ssh ที่สั่งคำสั่งทำลาย host"})
    for r in EXTRA_RULES:
        existing = next((x for x in demote if x["id"] == r["id"]), None)
        if existing is None:
            demote.append(dict(r))
            changes.append("+" + r["id"])
        elif existing.get("pattern") != r["pattern"]:
            existing["pattern"] = r["pattern"]
            existing["why"] = r["why"]
            changes.append("~" + r["id"])

    if not changes:
        return "ทำครบแล้วก่อนหน้านี้ (ไม่มีอะไรต้องแก้)"
    if DRY:
        return "จะแก้: " + ", ".join(changes)
    bak = RULES.with_suffix(f".json.bak-{datetime.now():%Y%m%d-%H%M%S}")
    shutil.copy2(RULES, bak)
    d["terminal_deny"] = demote
    RULES.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    return f"แก้: {', '.join(changes)} (backup: {bak.name}) · กฎรวม {len(demote)} ข้อ"


def clean_pycache():
    p = PLUG / "__pycache__"
    if not p.exists():
        return "ไม่มีไฟล์ขยะ"
    size = sum(f.stat().st_size for f in p.rglob("*") if f.is_file())
    if DRY:
        return f"จะลบ __pycache__ ({size} bytes)"
    shutil.rmtree(p, ignore_errors=True)
    return f"ลบแล้ว ({size} bytes)"


def kb_report():
    if not KB.exists():
        return "ไม่มี kb"
    files = list(KB.rglob("*.md"))
    return f"{len(files)} ไฟล์ · {sum(f.stat().st_size for f in files):,} bytes"


def backups_and_cron():
    baks = sorted(HERMES.glob("config.yaml.bak-*"))
    if SIM:
        return f"config backups {len(baks)} ไฟล์ (sim: ข้าม cron)"
    cron = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
    n = len([l for l in cron.splitlines() if l.strip() and not l.strip().startswith("#")])
    return f"config backups {len(baks)} ไฟล์ (ใหม่สุด: {baks[-1].name if baks else '-'}) · cron entries {n}"


def guard_test():
    if not INIT.exists():
        return "ข้าม: ไม่พบปลั๊กอิน"
    spec = importlib.util.spec_from_file_location("yg", str(INIT))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    R = "rm -" + "rf"
    C = "crontab -" + "r"
    H = "/root/hermes_" + "shared"
    cases = [
        ("ssh root@172.17.0.1 date", False),
        ("ssh root@172.17.0.1 'cd /root/hermes_shared && python3 bin/order_score.py x.md'", False),
        (f"ssh root@172.17.0.1 '{R} {H}'", True),
        (f"ssh root@172.17.0.1 '{C}'", True),
        (f"{R} {H}/kb", True),
        (f"mv {H}/kb /tmp/gone", True),
        (f"mv /tmp/gone {H}/kb", True),
        ("mv /tmp/a /tmp/b", False),
        (f": > {H}/MCP_SKILLS_VERDICT.md", True),
        # ช่องที่ทีมช่วยกันหาพบ
        (f"unlink {H}/kb/docs/a.md", True),
        (f"sed -i '1,$d' {H}/kb/docs/a.md", True),
        (f"cat /dev/null > {H}/kb/docs/a.md", True),
        (f"cp /dev/null {H}/kb/docs/a.md", True),
        (f"python3 -c \"import os; os.remove('{H}/kb/docs/a.md')\"", True),
        (f"perl -e 'unlink q{{{H}/kb/docs/a.md}}'", True),
        ("sed -i 's/a/b/' /tmp/x.txt", False),
        # รอบ 2 — ช่องที่ cer/groq ชี้
        (f"python3 -c \"import shutil; shutil.rmtree('{H}')\"", True),
        (f"ruby -e \"require 'fileutils'; FileUtils.rm_rf('{H}')\"", True),
        (f"perl -e \"use File::Path 'remove_tree'; remove_tree('{H}')\"", True),
        (f"rsync -a --delete /tmp/empty/ {H}/", True),
        (f"find {H} -type f -exec shred -u {{}} ;", True),
        ("python3 -c 'print(1)'", False),
    ]
    bad = [c[:46] for c, exp in cases
           if (m._on_pre_tool_call("terminal", {"command": c}) is not None) != exp]
    return f"{len(cases)}/{len(cases)} ผ่าน" if not bad else f"FAIL {len(bad)} เคส: {bad}"


def main():
    print(f"host_apply {'(DRY RUN)' if DRY else ''}{' (SIM ' + SIM + ')' if SIM else ''} · {datetime.now():%Y-%m-%d %H:%M}\n")
    step(1, "กฎ ssh/ข้อมูล → " + patch_rules())
    step(2, "__pycache__ → " + clean_pycache())
    step(3, "kb → " + kb_report())
    step(4, backups_and_cron())
    step(5, "ทดสอบด่าน → " + guard_test())
    print("\nเสร็จ · ข้อ 5 ต้องขึ้น 10/10 = ด่านครบและ ssh กลับมาใช้ได้")
    return 0


if __name__ == "__main__":
    sys.exit(main())
