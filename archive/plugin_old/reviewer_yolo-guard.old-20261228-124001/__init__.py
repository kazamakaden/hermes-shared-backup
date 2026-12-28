"""yolo-guard — ด่านกันคำสั่งอันตรายก่อน tool ทำงาน (ใช้คู่กับโหมดไม่ถาม = yolo)

v1.2
  • hot-reload: อ่าน rules.json ใหม่เมื่อ mtime เปลี่ยน (ไม่ต้องรีสตาร์ท)
  • ssh_deny: กฎที่ตรวจ "ก่อน" allow-list ⇒ ssh ที่สั่งทำลายถูกบล็อกแม้ปลายทางเป็น /tmp
  • ปิดช่อง `;` ในคำสั่ง远端: ใช้ .* แทน [^|;]*
หลักการ: เร็วได้ แต่ตัด 3 กลุ่มที่กู้คืนไม่ได้ — ทำลายไฟล์/ดิสก์ · ออกจาก sandbox ไปทำลาย host · ทำคีย์/config เสีย
ปิดชั่วคราว: env YOLO_GUARD_OFF=1
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Optional

RULES_PATH = Path(__file__).with_name("rules.json")
_rules_cache: dict[str, Any] = {}
_rules_mtime: float = -1.0
_MAXLEN = 8000


def _rules() -> dict:
    global _rules_cache, _rules_mtime
    try:
        m = RULES_PATH.stat().st_mtime
    except OSError:
        return _rules_cache or {"terminal_deny": [], "write_deny": [], "allow_even_if_matched": []}
    if m != _rules_mtime or not _rules_cache:
        try:
            _rules_cache = json.loads(RULES_PATH.read_text(encoding="utf-8"))
            _rules_mtime = m
        except Exception:
            if not _rules_cache:
                _rules_cache = {"terminal_deny": [], "write_deny": [], "allow_even_if_matched": []}
    return _rules_cache


def _off() -> bool:
    return os.environ.get("YOLO_GUARD_OFF", "").strip() in {"1", "true", "yes"}


def check_terminal(cmd: str) -> Optional[str]:
    r = _rules()
    # 1) กฎที่ห้ามเด็ดขาด — ตรวจก่อน allow-list (เช่น ssh ที่สั่งทำลาย)
    for rule in r.get("ssh_deny", []):
        if re.search(rule["pattern"], cmd, re.M | re.S):
            return f"{rule['id']}: {rule['why']}"
    # 2) ข้อยกเว้นที่ตั้งใจให้ผ่าน (เช่น rm -rf /tmp)
    if any(re.search(p, cmd) for p in r.get("allow_even_if_matched", [])):
        return None
    # 3) กฎทั่วไป
    for rule in r.get("terminal_deny", []):
        if re.search(rule["pattern"], cmd, re.M | re.S):
            return f"{rule['id']}: {rule['why']}"
    return None


def check_write(path: str) -> Optional[str]:
    p = path.strip().strip("'\"")
    for rule in _rules().get("write_deny", []):
        if re.search(rule["pattern"], p):
            return f"{rule['id']}: {rule['why']}"
    return None


def _args_dict(args: Any) -> dict:
    if isinstance(args, dict):
        return args
    try:
        return json.loads(args) if isinstance(args, str) else {}
    except Exception:
        return {}


def _on_pre_tool_call(tool_name: str = "", args: Any = None, **_: Any) -> Optional[dict[str, str]]:
    if _off():
        return None
    a = _args_dict(args)
    hit = None
    if tool_name == "terminal":
        hit = check_terminal(str(a.get("command") or "")[: _MAXLEN * 4])
    elif tool_name in {"write_file", "patch"}:
        hit = check_write(str(a.get("path") or ""))
    if not hit:
        return None
    return {
        "action": "block",
        "message": (
            f"yolo-guard บล็อกคำสั่งนี้ — {hit}\n"
            "ถ้าจำเป็นจริงให้ Kamin อนุมัติ หรือผู้พัฒนาตั้ง YOLO_GUARD_OFF=1 ชั่วคราว"
        ),
    }


def register(ctx) -> None:
    ctx.register_hook("pre_tool_call", _on_pre_tool_call)
