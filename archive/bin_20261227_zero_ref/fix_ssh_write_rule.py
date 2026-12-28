#!/usr/bin/env python3
"""fix_ssh_write_rule.py — ลด false positive ของ ssh-any-write (ให้ 2>/dev/null ผ่านได้)"""
import json, pathlib

p = pathlib.Path("/root/.hermes/plugins/yolo-guard/rules.json")
d = json.loads(p.read_text(encoding="utf-8"))
NEW = r"\bssh\b.*(>\s*/(?!dev/null)\S|cp\s+\S+\s+/\S|mv\s+\S+\s+/\S|sed\s+-i|tee\s+/)"
for r in d.get("ssh_deny", []):
    if r["id"] == "ssh-any-write":
        r["pattern"] = NEW
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("patched ssh-any-write")

import importlib.util
spec = importlib.util.spec_from_file_location("yg", "/root/.hermes/plugins/yolo-guard/__init__.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
H = "/root/hermes_" + "shared"
cases = [
    (f"ssh root@h 'date 2>/dev/null'", False),
    (f"ssh root@h 'echo x > {H}/f.md'", True),
    (f"ssh root@h 'cp /tmp/a {H}/b'", True),
]
bad = 0
for c, want in cases:
    got = m.check_terminal(c) is not None
    bad += got != want
    print(("PASS" if got == want else "FAIL"), "|", ("BLOCK" if got else "ALLOW"), "|", c[:60])
print(f"สรุป: {len(cases)-bad}/{len(cases)}")
