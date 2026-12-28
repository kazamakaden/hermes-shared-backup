#!/usr/bin/env python3
"""probe_keys.py — เทียบ fingerprint คีย์ container กับ authorized_keys บน host (อ่านเท่านั้น)"""
import pathlib, subprocess

AK = pathlib.Path("/root/.ssh/authorized_keys")
lines = AK.read_text(encoding="utf-8", errors="replace").splitlines()
print(f"authorized_keys: {len(lines)} บรรทัด")
for i, line in enumerate(lines, 1):
    if not line.strip() or line.strip().startswith("#"):
        continue
    if "command=" in line:
        kind = "FORCED"
    elif line.startswith("ssh-"):
        kind = "plain"
    else:
        kind = "?"
    p = pathlib.Path(f"/tmp/akline_{i}.pub")
    p.write_text(line + "\n", encoding="utf-8")
    r = subprocess.run(["ssh-keygen", "-lf", str(p)], capture_output=True, text=True)
    fp = r.stdout.split()[1] if r.stdout.startswith("2") or r.stdout.startswith("1") or r.stdout.startswith("3") else "?"
    bits = r.stdout.split()[0] if r.stdout else "?"
    comment = line.split()[-1][:40] if line.split() else ""
    print(f"  #{i} {kind:6} {bits:5} {fp}")
    p.unlink(missing_ok=True)
print("\ncontainer keys (ถ้ามีใน container นี้):")
for f in sorted(pathlib.Path("/root/.ssh").glob("id_*.pub")):
    r = subprocess.run(["ssh-keygen", "-lf", str(f)], capture_output=True, text=True)
    print("  ", f.name, r.stdout.strip()[:80])
print("\ncontainer private keys:", [p.name for p in pathlib.Path("/root/.ssh").glob("id_*") if p.suffix != ".pub"])
