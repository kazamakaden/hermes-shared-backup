#!/usr/bin/env python3
"""patch_research_engines.py — รันบน HOST เท่านั้น (root)
ทำ 3 อย่าง:
  1) ตัด openrouter ออกจาก ENGINES ของ research.py (engine ที่ถูกปลดแล้ว)
  2) ให้พิมพ์สาเหตุที่ engine ล้มเหลว (เดิมกลืน error ทำให้หาสาเหตุไม่ได้)
  3) สำรองไฟล์เดิม + บอกค่า hash ใหม่สำหรับอัปเดต manifest
usage: python3 /root/hermes_shared/bin/patch_research_engines.py [--apply]
ไม่ใส่ --apply = dry-run (แสดง diff เฉย ๆ)
"""
import hashlib, pathlib, shutil, sys

P = pathlib.Path("/root/hermes_shared/bin/research.py")
OLD = 'ENGINES = [("gemini", gemini), ("groq", groq), ("openrouter", openrouter)]'
NEW = 'ENGINES = [("gemini", gemini), ("groq", groq)]  # openrouter ถูกปลด (free router คืนข้อความเพี้ยน)'

OLD2 = '        errors.append(f"{name}: {exc}")'
NEW2 = '        errors.append(f"{name}: {exc}")\n        print(f"{name} failed: {str(exc)[:200]}", file=sys.stderr)'


def main():
    apply = "--apply" in sys.argv
    t = P.read_text(encoding="utf-8")
    if OLD not in t:
        print("SKIP: ไม่พบบรรทัด ENGINES แบบเดิม (อาจถูกแก้แล้ว)")
        print("บรรทัดปัจจุบัน:", [l for l in t.splitlines() if l.startswith("ENGINES")])
        return 1
    t2 = t.replace(OLD, NEW).replace(OLD2, NEW2)
    if not apply:
        print("--- dry-run: จะเปลี่ยน")
        print("-", OLD)
        print("+", NEW)
        print("+ print สาเหตุ error ของ engine ที่ล้มเหลว")
        print("รันซ้ำด้วย --apply เพื่อแก้จริง")
        return 0
    bak = P.with_suffix(".py.bak")
    shutil.copy2(P, bak)
    P.write_text(t2, encoding="utf-8")
    h = hashlib.sha256(P.read_bytes()).hexdigest()
    print(f"OK: แก้แล้ว · สำรอง {bak} · sha256={h}")
    print("\nต้องอัปเดต manifest ต่อ (คัดลอกวางทั้งบล็อก):")
    print(f"""python3 - <<'PY'
import hashlib, json, pathlib
m = pathlib.Path("/usr/local/sbin/host_exec.manifest")
p = pathlib.Path("/root/hermes_shared/bin/research.py")
d = json.loads(m.read_text(encoding="utf-8"))
d["research.py"] = hashlib.sha256(p.read_bytes()).hexdigest()
m.write_text(json.dumps(d, indent=1), encoding="utf-8")
print("manifest updated:", d["research.py"])
PY""")
    print("\nทดสอบว่า bridge ยังรันได้:")
    print('  python3 -c "import json;print(json.dumps({\'op\':\'run\',\'args\':{\'script\':\'research.py\',\'argv\':[\'/root/hermes_shared/tmp/q1.md\',\'/root/hermes_shared/tmp/q2.md\',\'/root/hermes_shared/tmp/q1.out.md\']}}))" | ssh root@127.0.0.1')
    return 0


if __name__ == "__main__":
    sys.exit(main())
