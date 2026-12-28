#!/usr/bin/env python3
"""install_upgrade4.py — ซ่อมตามผลตรวจรอบ 4 (idempotent)

1) symlink /root/.hermes/AGENTS.md → /root/hermes_shared/AGENTS.md (สำรองของเก่า)
2) ย้าย plugins/*.old-* ออกจากโฟลเดอร์ plugins ของทุก profile
3) เพิ่ม lang-guard ใน plugins.enabled ของ coder/reviewer/writer
4) เพิ่ม fallback_providers (groq) ใน config หลัก + mom
5) แก้ writer config: provider openrouter → groq (คีย์เป็น Groq)
6) บีบ profiles/*/memories/USER.md ถ้า > 1250 (เพดาน 1375)
รันบน host: python3 /root/hermes_shared/bin/install_upgrade4.py
"""
import pathlib
import shutil
import sys
from datetime import datetime

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
HERMES = pathlib.Path("/root/.hermes")
ARCH = SH / "archive"


def backup(p: pathlib.Path) -> None:
    shutil.copy2(p, p.with_name(p.name + f".bak-{datetime.now():%Y%m%d-%H%M%S}"))


def step1_agents_link() -> None:
    dst = HERMES / "AGENTS.md"
    src = SH / "AGENTS.md"
    if dst.is_symlink():
        print("[1] AGENTS.md เป็น symlink แล้ว")
        return
    if dst.exists():
        ARCH.mkdir(parents=True, exist_ok=True)
        old = ARCH / f"AGENTS_host_{datetime.now():%Y%m%d}.md"
        shutil.copy2(dst, old)
        dst.unlink()
        print(f"[1] สำรอง AGENTS.md เก่า → {old.name}")
    dst.symlink_to(src)
    print("[1] AGENTS.md → symlink ไป", src)


def step2_move_old_plugins() -> None:
    for d in sorted(HERMES.glob("profiles/*/plugins/*.old-*")):
        if not d.is_dir():
            continue
        tgt = ARCH / "plugin_old" / f"{d.parent.parent.name}_{d.name}"
        tgt.parent.mkdir(parents=True, exist_ok=True)
        if tgt.exists():
            shutil.rmtree(tgt)
        shutil.move(str(d), str(tgt))
        print(f"[2] ย้าย {d} → {tgt}")


def step3_enable_lang_guard() -> None:
    for p in ("coder", "reviewer", "writer"):
        c = HERMES / "profiles" / p / "config.yaml"
        if not c.is_file():
            continue
        t = c.read_text(encoding="utf-8")
        if "lang-guard" in t.split("plugins:", 1)[-1].split("model:", 1)[0]:
            continue
        if "    - yolo-guard\n" in t:
            t = t.replace("    - yolo-guard\n", "    - yolo-guard\n    - lang-guard\n", 1)
            backup(c)
            c.write_text(t, encoding="utf-8")
            print(f"[3] {p}: +lang-guard")


def step4_fallback() -> None:
    fb = ("fallback_providers:\n"
          "  - provider: groq\n"
          "    model: openai/gpt-oss-120b\n")
    for f in (HERMES / "config.yaml", HERMES / "profiles" / "mom" / "config.yaml"):
        if not f.is_file():
            continue
        t = f.read_text(encoding="utf-8")
        if "fallback_providers" in t:
            continue
        if not t.endswith("\n"):
            t += "\n"
        backup(f)
        f.write_text(t + fb, encoding="utf-8")
        print(f"[4] {f.parent.name}: +fallback_providers groq")


def step5_writer_provider() -> None:
    c = HERMES / "profiles" / "writer" / "config.yaml"
    if not c.is_file():
        return
    t = c.read_text(encoding="utf-8")
    if "provider: openrouter" in t:
        t = t.replace("provider: openrouter", "provider: groq", 1)
        backup(c)
        c.write_text(t, encoding="utf-8")
        print("[5] writer: provider openrouter → groq")


def step6_trim_user() -> None:
    lim = 1250
    for f in sorted(HERMES.glob("profiles/*/memories/USER.md")):
        txt = f.read_text(encoding="utf-8", errors="replace")
        if len(txt) <= lim:
            continue
        ARCH.mkdir(parents=True, exist_ok=True)
        bak = ARCH / "memory_trims" / f"{f.parent.parent.name}_USER_{datetime.now():%Y%m%d}.md"
        bak.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, bak)
        lines = txt.splitlines(keepends=True)
        while lines and sum(len(x) for x in lines) > lim:
            lines.pop()
        f.write_text("".join(lines).rstrip() + "\n", encoding="utf-8")
        print(f"[6] {f.parent.parent.name}: USER.md {len(txt)} → {len(''.join(lines))}")


def main() -> int:
    step1_agents_link()
    step2_move_old_plugins()
    step3_enable_lang_guard()
    step4_fallback()
    step5_writer_provider()
    step6_trim_user()
    return 0


if __name__ == "__main__":
    sys.exit(main())
