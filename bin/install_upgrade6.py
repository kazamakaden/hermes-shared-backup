#!/usr/bin/env python3
"""install_upgrade6.py — ผลตรวจรอบ 6 (idempotent)

1) ลบรายการอันตรายออกจาก command_allowlist (delete in root path / pipe credential)
2) mom profile: stt → groq+th, reasoning_effort low, /shared rw→ro, จำกัด platform_toolsets.line
รันบน host: python3 /root/hermes_shared/bin/install_upgrade6.py
"""
import pathlib
import re
import shutil
import sys
from datetime import datetime

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
HERMES = pathlib.Path("/root/.hermes")

BAD_ALLOW = [
    "  - delete in root path\n",
    "  - pipe a credential file into a curl/wget upload (possible exfiltration)\n",
]


def backup(p: pathlib.Path) -> None:
    shutil.copy2(p, p.with_name(p.name + f".bak-{datetime.now():%Y%m%d-%H%M%S}"))


def fix_allowlist(cfg: pathlib.Path) -> None:
    txt = cfg.read_text(encoding="utf-8")
    lines = txt.splitlines(keepends=True)
    out, n = [], 0
    for ln in lines:
        if ln in BAD_ALLOW:
            n += 1
            continue
        out.append(ln)
    if n:
        backup(cfg)
        cfg.write_text("".join(out), encoding="utf-8")
        print(f"[1] {cfg.parent.name if 'profiles' in str(cfg) else 'main'}: ตัด allowlist {n} รายการ")


def fix_mom() -> None:
    m = HERMES / "profiles" / "mom" / "config.yaml"
    t = m.read_text(encoding="utf-8")
    orig = t
    # stt: provider groq + language th
    if "provider: groq" not in t.split("stt:", 1)[-1].split("\ncode_execution", 1)[0]:
        t = re.sub(r"(^stt:\n(  .*\n)*?)  language: en\n",
                   r"\1  provider: groq\n  language: th\n", t, count=1, flags=re.M)
    # reasoning low
    t = t.replace("  reasoning_effort: high\n", "  reasoning_effort: low\n")
    # /shared ro
    t = t.replace("    - /root/hermes_shared:/shared:rw\n", "    - /root/hermes_shared:/shared:ro\n")
    # platform_toolsets.line
    if not re.search(r"^  line:\s*$", t, re.M):
        t = t.replace("platform_toolsets:\n  cli:\n",
                      "platform_toolsets:\n  line:\n    - web\n    - vision\n    - memory\n    - tts\n  cli:\n", 1)
    if t != orig:
        backup(m)
        m.write_text(t, encoding="utf-8")
        print("[2] mom config: stt groq/th · reasoning low · /shared ro · line toolsets")


def main() -> int:
    for p in [HERMES / "config.yaml"] + [HERMES / "profiles" / x / "config.yaml" for x in ("mom", "coder", "reviewer", "writer")]:
        if p.is_file():
            fix_allowlist(p)
    fix_mom()
    return 0


if __name__ == "__main__":
    sys.exit(main())
