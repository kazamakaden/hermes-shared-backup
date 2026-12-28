#!/usr/bin/env python3
"""install_upgrade2.py — ติดตั้ง lang-guard plugin + เปิดใน config หลัก/โปรไฟล์ mom (idempotent)

รันบน host: python3 /root/hermes_shared/bin/install_upgrade2.py
"""
import json
import pathlib
import shutil
import sys
from datetime import datetime

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
SRC = SH / "upgrade2" / "lang-guard"
HERMES = pathlib.Path("/root/.hermes")
PLUG = HERMES / "plugins" / "lang-guard"
MAIN = HERMES / "config.yaml"
MOM = HERMES / "profiles" / "mom" / "config.yaml"

ENTRY = ("  entries:\n"
         "    yolo-guard:\n"
         "      granted_capabilities:\n"
         "        - tools.override\n"
         "      allow_tool_override: true\n")


def backup(p: pathlib.Path) -> None:
    b = p.with_name(p.name + f".bak-{datetime.now():%Y%m%d-%H%M%S}")
    shutil.copy2(p, b)
    print("  backup:", b.name)


def main() -> int:
    # 1) plugin files
    PLUG.mkdir(parents=True, exist_ok=True)
    for f in ("plugin.yaml", "__init__.py"):
        shutil.copy2(SRC / f, PLUG / f)
    print("[1] plugin →", PLUG)

    # 2) main config: ensure enabled lists yolo-guard + lang-guard
    t = MAIN.read_text(encoding="utf-8")
    changed = False
    if "    - lang-guard\n" not in t:
        if "    - yolo-guard\n" in t:
            t = t.replace("    - yolo-guard\n", "    - yolo-guard\n    - lang-guard\n", 1)
        else:
            print("  !! ไม่พบ yolo-guard ใน plugins.enabled ของ config หลัก")
            return 1
        changed = True
    if changed:
        backup(MAIN)
        MAIN.write_text(t, encoding="utf-8")
        print("[2] config หลัก: +lang-guard")
    else:
        print("[2] config หลัก: มี lang-guard แล้ว")

    # 3) mom profile: add plugins.enabled + yolo-guard entry
    m = MOM.read_text(encoding="utf-8")
    if "yolo-guard" in m:
        print("[3] mom: มี yolo-guard แล้ว")
    else:
        lines = m.splitlines(keepends=True)
        out, i, done = [], 0, False
        while i < len(lines):
            ln = lines[i]
            out.append(ln)
            if not done and ln.startswith("plugins:"):
                out.append("  enabled:\n    - yolo-guard\n    - lang-guard\n")
                out.append(ENTRY)
                while i + 1 < len(lines) and lines[i + 1].startswith("  ") and not lines[i + 1].startswith("  enabled"):
                    i += 1
                    out.append(lines[i])
                done = True
            i += 1
        if not done:
            print("  !! mom config ไม่มี blocks plugins:")
            return 1
        backup(MOM)
        MOM.write_text("".join(out), encoding="utf-8")
        print("[3] mom config: +yolo-guard +lang-guard")
    return 0


if __name__ == "__main__":
    sys.exit(main())
