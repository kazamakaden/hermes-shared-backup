#!/usr/bin/env python3
"""install_upgrade7.py — เก็บกวาด allowlist อันตราย + /shared rw→ro ในทุก profile ที่เหลือ (idempotent)"""
import pathlib
import shutil
import sys
from datetime import datetime

HERMES = pathlib.Path("/root/.hermes")
BAD_ALLOW = [
    "  - delete in root path\n",
    "  - pipe a credential file into a curl/wget upload (possible exfiltration)\n",
]


def backup(p: pathlib.Path) -> None:
    shutil.copy2(p, p.with_name(p.name + f".bak-{datetime.now():%Y%m%d-%H%M%S}"))


def main() -> int:
    changed = 0
    for cfg in sorted(HERMES.glob("profiles/*/config.yaml")):
        t = cfg.read_text(encoding="utf-8")
        o = t
        for bad in BAD_ALLOW:
            t = t.replace(bad, "")
        t = t.replace("/root/hermes_shared:/shared:rw", "/root/hermes_shared:/shared:ro")
        if t != o:
            backup(cfg)
            cfg.write_text(t, encoding="utf-8")
            changed += 1
            print("[fix]", cfg.parent.name)
    print("profiles แก้:", changed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
