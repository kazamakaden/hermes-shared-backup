#!/usr/bin/env python3
"""install_upgrade3.py — ซ่อมปลั๊กอินราย profile + config mom + บีบ MEMORY.md ที่เกินเพดาน

รันบน host: python3 /root/hermes_shared/bin/install_upgrade3.py
"""
import pathlib
import shutil
import sys
from datetime import datetime

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
HERMES = pathlib.Path("/root/.hermes")
SRC_PLUG = HERMES / "plugins"
PROFS = ["mom", "coder", "reviewer", "writer"]
MEM_LIMIT = 2100
ARCH = SH / "archive" / "memory_trims"


def link_plugins() -> None:
    for p in PROFS:
        pdir = HERMES / "profiles" / p / "plugins"
        pdir.mkdir(parents=True, exist_ok=True)
        for name in ("yolo-guard", "lang-guard"):
            dst = pdir / name
            src = SRC_PLUG / name
            if not src.exists():
                print(f"  !! ไม่มี {src}")
                continue
            if dst.is_symlink():
                continue
            if dst.exists():
                bak = pdir / f"{name}.old-{datetime.now():%Y%m%d-%H%M%S}"
                shutil.move(str(dst), str(bak))
            dst.symlink_to(src)
        print(f"[1] {p}/plugins: yolo-guard, lang-guard → symlink")


def fix_mom() -> None:
    m = HERMES / "profiles" / "mom" / "config.yaml"
    lines = m.read_text(encoding="utf-8").splitlines(keepends=True)
    out, i, changed = [], 0, False
    while i < len(lines):
        ln = lines[i]
        if ln.rstrip() == "mcp_servers:":
            # ตัดบล็อก supabase (บรรทัดย่อยที่ indent >= 2) จนถึงหัวข้อถัดไป
            i += 1
            while i < len(lines) and (lines[i].startswith("  ") or lines[i].strip() == ""):
                if lines[i].strip() == "" and (i + 1 >= len(lines) or not lines[i + 1].startswith("  ")):
                    break
                i += 1
            changed = True
            continue
        out.append(ln)
        i += 1
    txt = "".join(out)
    if "approvals:" in txt and "  mode:" not in txt.split("approvals:", 1)[1].split("\n")[1]:
        pass
    if "approvals:" in txt:
        if not any(l.strip().startswith("mode:") for l in txt.split("approvals:", 1)[1].splitlines()[1:4]):
            txt = txt.replace("approvals:\n", 'approvals:\n  mode: "off"\n', 1)
            changed = True
    elif "approvals:" not in txt:
        txt += '\napprovals:\n  mode: "off"\n'
        changed = True
    if changed:
        bak = m.with_name(m.name + f".bak-{datetime.now():%Y%m%d-%H%M%S}")
        shutil.copy2(m, bak)
        m.write_text(txt, encoding="utf-8")
        print("[2] mom config: ปิด mcp supabase + approvals.mode=off (backup:", bak.name, ")")
    else:
        print("[2] mom config: ไม่ต้องแก้")


def trim_memories() -> None:
    ARCH.mkdir(parents=True, exist_ok=True)
    for d in sorted((HERMES / "profiles").glob("*/memories/MEMORY.md")):
        p = d.parent.parent.name
        f = d
        txt = f.read_text(encoding="utf-8", errors="replace")
        if len(txt) <= MEM_LIMIT:
            continue
        bak = ARCH / f"{p}_MEMORY_{datetime.now():%Y%m%d}.md"
        shutil.copy2(f, bak)
        lines = txt.splitlines(keepends=True)
        while lines and sum(len(x) for x in lines) > MEM_LIMIT:
            lines.pop()
        f.write_text("".join(lines).rstrip() + "\n", encoding="utf-8")
        print(f"[3] {p}: MEMORY.md {len(txt)} → {len(''.join(lines))} (สำเนา: {bak.name})")


def main() -> int:
    link_plugins()
    fix_mom()
    trim_memories()
    return 0


if __name__ == "__main__":
    sys.exit(main())
