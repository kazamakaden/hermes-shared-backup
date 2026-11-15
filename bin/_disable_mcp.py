#!/usr/bin/env python3
"""_disable_mcp.py — ปิด MCP 3 ตัว (supabase/context7/deepwiki) แบบมี backup + ตรวจ YAML
ทำเฉพาะที่จำเป็น: ไม่แตะบรรทัดอื่นของ config
"""
import datetime, pathlib, re, shutil, sys

CFG = pathlib.Path("/root/.hermes/config.yaml")
TARGETS = {"supabase", "context7", "deepwiki"}

if not CFG.exists():
    sys.exit("ไม่พบ config.yaml")

bak = CFG.with_suffix(f".yaml.bak-{datetime.datetime.now():%Y%m%d-%H%M%S}")
shutil.copy2(CFG, bak)
print("backup:", bak.name, bak.stat().st_size, "bytes")

lines = CFG.read_text(encoding="utf-8").splitlines()
try:
    start = next(i for i, l in enumerate(lines) if re.match(r"^mcp_servers:\s*$", l))
except StopIteration:
    sys.exit("ไม่พบบล็อก mcp_servers:")

# หาเส้นแบ่งบล็อก (บรรทัดถัดไปที่ indent 0 และไม่ว่าง)
end = len(lines)
for i in range(start + 1, len(lines)):
    l = lines[i]
    if l.strip() and not l.startswith(" "):
        end = i
        break

block = lines[start:end]
out, i, touched = [], 0, []
while i < len(block):
    l = block[i]
    m = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", l)
    if m and m.group(1) in TARGETS:
        name = m.group(1)
        out.append(l)
        # หาช่วงของ server นี้
        j = i + 1
        seg = []
        while j < len(block) and not re.match(r"^  [A-Za-z0-9_-]+:\s*$", block[j]) and not re.match(r"^[^ ]", block[j]):
            seg.append(block[j]); j += 1
        has_flag = any(re.match(r"^    enabled:", s) for s in seg)
        if has_flag:
            seg = [("    enabled: false" if re.match(r"^    enabled:", s) else s) for s in seg]
        else:
            seg = ["    enabled: false"] + seg
        out.extend(seg)
        touched.append(name)
        i = j
        continue
    out.append(l); i += 1

new_lines = lines[:start] + out + lines[end:]
CFG.write_text("\n".join(new_lines) + "\n", encoding="utf-8")

# ตรวจ YAML ยังอ่านได้
try:
    import yaml  # type: ignore
    d = yaml.safe_load(CFG.read_text(encoding="utf-8"))
    srv = d.get("mcp_servers", {})
    print("YAML OK · mcp_servers =", {k: v.get("enabled") for k, v in srv.items()})
except Exception as e:
    shutil.copy2(bak, CFG)
    sys.exit(f"YAML พัง → คืน backup แล้ว: {e}")
print("ปิดแล้ว:", touched)
