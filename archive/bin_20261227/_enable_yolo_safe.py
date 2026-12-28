#!/usr/bin/env python3
"""_enable_yolo_safe.py — เปิด approval mode = off (yolo) + เปิด plugin yolo-guard
ทำแบบ text-edit รักษารูปแบบเดิม + backup + ตรวจ YAML
"""
import datetime, pathlib, re, shutil, sys

CFG = pathlib.Path("/root/.hermes/config.yaml")
bak = CFG.with_suffix(f".yaml.bak-{datetime.datetime.now():%Y%m%d-%H%M%S}")
shutil.copy2(CFG, bak)
print("backup:", bak.name)

lines = CFG.read_text(encoding="utf-8").splitlines()

def ensure_block(lines, header, kv, insert_after_header=True):
    """ถ้ามี header อยู่แล้วและมี key ภายใน → แทนค่า; ถ้าไม่มี → ใส่หลัง header"""
    try:
        i = next(k for k, l in enumerate(lines) if l.rstrip() == header)
    except StopIteration:
        lines += [header] + [f"  {k}: {v}" for k, v in kv.items()]
        return lines
    # หาขอบเขตบล็อก
    j = i + 1
    while j < len(lines) and (not lines[j].strip() or lines[j].startswith("  ")):
        j += 1
    for k, v in kv.items():
        pat = re.match(rf"^  {re.escape(k)}:\s*(.*)$", "")
        found = False
        for m in range(i + 1, j):
            mm = re.match(rf"^  {re.escape(k)}:\s*(.*)$", lines[m])
            if mm:
                lines[m] = f"  {k}: {v}"
                found = True
                break
        if not found:
            lines.insert(i + 1, f"  {k}: {v}")
            j += 1
    return lines

lines = ensure_block(lines, "approvals:", {"mode": "off"})
lines = ensure_block(lines, "plugins:", {"enabled": "[yolo-guard]"})
CFG.write_text("\n".join(lines) + "\n", encoding="utf-8")

try:
    import yaml  # type: ignore
    d = yaml.safe_load(CFG.read_text(encoding="utf-8"))
except Exception as e:
    shutil.copy2(bak, CFG)
    sys.exit(f"YAML พัง คืน backup: {e}")
print("approvals:", d.get("approvals"))
print("plugins:", {k: v for k, v in (d.get("plugins") or {}).items() if k in {"enabled", "disabled"}})
print("mcp:", {k: v.get("enabled") for k, v in (d.get("mcp_servers") or {}).items()})
