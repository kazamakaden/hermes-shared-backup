#!/usr/bin/env python3
"""install_upgrade5.py — ซ่อม groq provider/keys ตามผลตรวจรอบ 5 (idempotent)

1) ลบ GROQ_API_KEY ที่ใช้ไม่ได้ (401) ออกจาก .env หลัก + coder/reviewer/writer
2) เพิ่ม GROQ_API_KEY ที่ใช้ได้เข้า mom/.env + providers.groq ใน mom config
3) reviewer: provider openrouter → groq
4) writer: เอา api_key ที่ฝังใน config ออก (ให้ดึงจาก .env)
5) เพิ่ม providers.groq ให้ profile ที่ต้องใช้ + fallback_providers (coder→groq, reviewer/writer→deepseek)
รันบน host: python3 /root/hermes_shared/bin/install_upgrade5.py
"""
import json
import pathlib
import re
import shutil
import sys
import urllib.error
import urllib.request
from datetime import datetime

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
HERMES = pathlib.Path("/root/.hermes")
GROQ_BLOCK = "  groq:\n    api: https://api.groq.com/openai/v1\n    key_env: GROQ_API_KEY\n"


def backup(p: pathlib.Path) -> None:
    shutil.copy2(p, p.with_name(p.name + f".bak-{datetime.now():%Y%m%d-%H%M%S}"))


def key_ok(k: str) -> bool:
    req = urllib.request.Request("https://api.groq.com/openai/v1/models",
                                 headers={"Authorization": "Bearer " + k, "User-Agent": "curl/8.5.0"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            return r.status == 200
    except Exception:
        return False


def groq_lines(p: pathlib.Path):
    try:
        return [l.split("=", 1)[1].strip().strip('"').strip("'")
                for l in p.read_text(encoding="utf-8", errors="replace").splitlines()
                if l.startswith("GROQ_API_KEY=")]
    except OSError:
        return []


def main() -> int:
    main_env = HERMES / ".env"
    keys = groq_lines(main_env)
    valid = [k for k in keys if key_ok(k)]
    good = valid[-1] if valid else ""
    print("[0] groq keys หลัก:", [(k[:6] + "...", key_ok(k)) for k in keys])

    envs = [main_env] + [HERMES / "profiles" / p / ".env" for p in ("coder", "reviewer", "writer", "mom")]
    for e in envs:
        if not e.is_file():
            continue
        lines = e.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
        out, removed = [], 0
        has_good = False
        for ln in lines:
            if ln.startswith("GROQ_API_KEY="):
                k = ln.split("=", 1)[1].strip().strip('"').strip("'")
                if k in valid:
                    if has_good:            # ซ้ำ — เก็บตัวเดียว
                        removed += 1
                        continue
                    has_good = True
                    out.append(ln)
                else:
                    removed += 1
                continue
            out.append(ln)
        if not has_good and good and e == HERMES / "profiles" / "mom" / ".env":
            out.append(f"GROQ_API_KEY={good}\n")
            has_good = True
            removed = -1
        if removed:
            backup(e)
            e.write_text("".join(out), encoding="utf-8")
            print(f"[1] {e.parent.name}/.env: แก้ groq key ({'เพิ่ม' if removed < 0 else 'ลบ ' + str(removed) + ' บรรทัด'})")

    # providers.groq + fallback
    def ensure_provider(cfg: pathlib.Path) -> bool:
        t = cfg.read_text(encoding="utf-8")
        if re.search(r"^providers:\s*\n(?:  .*\n)*?  groq:", t, re.M):
            return False
        if re.search(r"^providers:", t, re.M):
            t = re.sub(r"(^providers:\s*\n(?:  .*\n)*)", lambda m: m.group(1) + GROQ_BLOCK, t, count=1, flags=re.M)
        else:
            if not t.endswith("\n"):
                t += "\n"
            t += "\nproviders:\n" + GROQ_BLOCK
        backup(cfg)
        cfg.write_text(t, encoding="utf-8")
        return True

    def ensure_fallback(cfg: pathlib.Path, provider: str, model: str) -> None:
        t = cfg.read_text(encoding="utf-8")
        if "fallback_providers" in t:
            return
        backup(cfg)
        cfg.write_text(t.rstrip("\n") + f"\nfallback_providers:\n  - provider: {provider}\n    model: {model}\n",
                       encoding="utf-8")
        print(f"[5] {cfg.parent.name if 'profiles' in str(cfg) else 'main'}: +fallback {provider}/{model}")

    # reviewer → groq
    rv = HERMES / "profiles" / "reviewer" / "config.yaml"
    t = rv.read_text(encoding="utf-8")
    if "provider: openrouter" in t:
        backup(rv)
        rv.write_text(t.replace("provider: openrouter", "provider: groq", 1), encoding="utf-8")
        print("[3] reviewer: openrouter → groq")

    # writer: เอา api_key ใน model block ออก
    wr = HERMES / "profiles" / "writer" / "config.yaml"
    t = wr.read_text(encoding="utf-8")
    t2 = re.sub(r"^(model:\n(?:  .*\n)*?)  api_key: gsk_\S+\n", r"\1", t, count=1, flags=re.M)
    if t2 != t:
        backup(wr)
        wr.write_text(t2, encoding="utf-8")
        print("[4] writer: ลบ api_key ที่ฝังใน config")

    for p in ("coder", "reviewer", "writer", "mom"):
        cfg = HERMES / "profiles" / p / "config.yaml"
        if cfg.is_file() and ensure_provider(cfg):
            print(f"[5] {p}: +providers.groq")

    ensure_fallback(HERMES / "profiles" / "coder" / "config.yaml", "groq", "openai/gpt-oss-120b")
    ensure_fallback(HERMES / "profiles" / "reviewer" / "config.yaml", "deepseek", "deepseek-flash")
    ensure_fallback(HERMES / "profiles" / "writer" / "config.yaml", "deepseek", "deepseek-flash")
    return 0


if __name__ == "__main__":
    sys.exit(main())
