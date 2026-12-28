#!/usr/bin/env python3
"""grant_yolo_capability.py — ให้สิทธิ์ tools.override แก่ปลั๊กอิน yolo-guard

สาเหตุ: log ขึ้น `capability_check plugin=yolo-guard capability=tools.override decision=deny evidence=not granted`
⇒ hook ถูกโหลดแต่ไม่มีสิทธิ์บล็อก tool จึงไม่ทำงาน

ทำ: ประกาศ capability ใน plugin.yaml + บันทึก granted_capabilities ใน config.yaml (มี backup)
     แล้วตรวจด้วยฟังก์ชันจริงของ Hermes
"""
import json
import pathlib
import shutil
import sys
from datetime import datetime

HERMES = pathlib.Path("/root/.hermes")
CFG = HERMES / "config.yaml"
PLUG_DIR = HERMES / "plugins/yolo-guard"
PLUG_YAML = PLUG_DIR / "plugin.yaml"
STEM = "yolo-guard"
CAP = "tools.override"


def backup(p: pathlib.Path) -> pathlib.Path:
    bak = p.with_suffix(f"{p.suffix}.bak-{datetime.now():%Y%m%d-%H%M%S}")
    shutil.copy2(p, bak)
    return bak


def ensure_plugin_yaml() -> str:
    txt = PLUG_YAML.read_text(encoding="utf-8")
    if "capabilities:" in txt:
        return "plugin.yaml มี capabilities แล้ว"
    bak = backup(PLUG_YAML)
    txt = txt.rstrip() + f"\ncapabilities:\n  - {CAP}\n"
    PLUG_YAML.write_text(txt, encoding="utf-8")
    return f"เพิ่ม capabilities ใน plugin.yaml (backup: {bak.name})"


def ensure_config() -> str:
    import yaml  # type: ignore
    d = yaml.safe_load(CFG.read_text(encoding="utf-8")) or {}
    plugins = d.setdefault("plugins", {})
    entries = plugins.setdefault("entries", {})
    entry = entries.setdefault(STEM, {})
    granted = set(entry.get("granted_capabilities") or [])
    if CAP in granted:
        return "config มี granted_capabilities แล้ว"
    granted.add(CAP)
    entry["granted_capabilities"] = sorted(granted)
    entry.setdefault("allow_tool_override", True)  # legacy gate ที่ enforcement site บางจุดยังอ่าน
    bak = backup(CFG)
    CFG.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return f"บันทึก granted_capabilities ใน config.yaml (backup: {bak.name})"


def verify() -> str:
    sys.path.insert(0, "/root/.hermes/hermes-agent")
    from hermes_cli.plugin_capabilities import plugin_capability_granted  # type: ignore
    ok = plugin_capability_granted(STEM, CAP)
    return f"plugin_capability_granted({STEM}, {CAP}) = {ok}"


def main():
    print("[1]", ensure_plugin_yaml())
    print("[2]", ensure_config())
    import yaml
    d = yaml.safe_load(CFG.read_text(encoding="utf-8"))
    print("[3] plugins.entries:", json.dumps(d["plugins"].get("entries", {}), ensure_ascii=False))
    print("[4] approvals.mode:", d.get("approvals", {}).get("mode"))
    print("[5]", verify())
    print("\nต้องรีสตาร์ท gateway 1 ครั้งให้ hook โหลดพร้อมสิทธิ์ใหม่")
    return 0


if __name__ == "__main__":
    sys.exit(main())
