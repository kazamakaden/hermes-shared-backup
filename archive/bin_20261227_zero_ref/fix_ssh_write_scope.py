#!/usr/bin/env python3
"""fix_ssh_write_scope.py — จำกัด ssh-any-write ให้บล็อกเฉพาะ path สำคัญ (/root,/shared,/etc)"""
import json, pathlib, importlib.util

P = pathlib.Path("/root/.hermes/plugins/yolo-guard/rules.json")
NEW = (r"\bssh\b.*(>\s*/(?:root|shared|etc)/|cp\s+\S+\s+/(?:root|shared|etc)/"
       r"|mv\s+\S+\s+/(?:root|shared|etc)/|sed\s+-i[^|;]*/(?:root|shared|etc)/|tee\s+/(?:root|shared|etc)/)")
d = json.loads(P.read_text(encoding="utf-8"))
for r in d.get("ssh_deny", []):
    if r["id"] == "ssh-any-write":
        r["pattern"] = NEW
P.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("patched ssh-any-write (sensitive roots only)")

spec = importlib.util.spec_from_file_location("yg", "/root/.hermes/plugins/yolo-guard/__init__.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
H = "/root/hermes_" + "shared"
cases = [
    ("ssh root@h 'cd /root/hermes_shared && python3 x.py > /tmp/out.txt'", False),
    (f"ssh root@h 'echo x > {H}/f.md'", True),
    (f"ssh root@h 'tee {H}/log.txt'", True),
    ("ssh root@h 'date 2>/dev/null'", False),
]
bad = 0
for c, want in cases:
    got = m.check_terminal(c) is not None
    bad += got != want
    print(("PASS" if got == want else "FAIL"), "|", ("BLOCK" if got else "ALLOW"), "|", c[:64])
print(f"สรุป: {len(cases)-bad}/{len(cases)}")
