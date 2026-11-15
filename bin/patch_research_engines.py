#!/usr/bin/env python3
"""patch_research_engines.py (v2) — รันบน HOST เท่านั้น (root)
แก้ research.py ให้:
  1) ตัด openrouter ออก (engine ปลดแล้ว — free router คืนข้อความเพี้ยน)
  2) เพิ่ม deepseek เป็นตัวสำรองสุดท้าย (มีคีย์อยู่แล้วใน .env, ราคา ~$0.30/$1.20 ต่อ 1M)
  3) พิมพ์สาเหตุที่ engine ล้มเหลว (เดิมกลืน error)
สำรองไฟล์เดิมเป็น research.py.bak ก่อนแก้ทุกครั้ง
usage: python3 /root/hermes_shared/bin/patch_research_engines.py [--apply] [--path FILE]
"""
import hashlib, pathlib, shutil, sys

P = pathlib.Path("/root/hermes_shared/bin/research.py")
if "--path" in sys.argv:
    P = pathlib.Path(sys.argv[sys.argv.index("--path") + 1])

ANCHOR_DEF = 'ENGINES = [("gemini", gemini), ("groq", groq), ("openrouter", openrouter)]'
NEW_DEF = '''def deepseek(prompt):
    """ตัวสำรองสุดท้าย: DeepSeek (คีย์มีอยู่แล้ว, ถูกและเสถียร)"""
    key = env("DEEPSEEK_API_KEY")
    if not key:
        raise RuntimeError("DEEPSEEK_API_KEY missing")
    return openai_style("https://api.deepseek.com/chat/completions",
                        key, env("DEEPSEEK_MODEL") or "deepseek-chat", prompt, 170)


ENGINES = [("gemini", gemini), ("groq", groq), ("deepseek", deepseek)]  # openrouter ถูกปลด'''

OLD_ERR = '        errors.append(f"{name}: {exc}")'
NEW_ERR = ('        errors.append(f"{name}: {exc}")\n'
           '            print(f"{name} failed: {str(exc)[:200]}", file=sys.stderr)')


def main():
    apply = "--apply" in sys.argv
    t = P.read_text(encoding="utf-8")
    if ANCHOR_DEF not in t:
        print("SKIP: ไม่พบบรรทัด ENGINES เดิม (อาจแก้แล้ว)")
        print("บรรทัดปัจจุบัน:", [l for l in t.splitlines() if l.startswith("ENGINES")])
        return 1
    t2 = t.replace(ANCHOR_DEF, NEW_DEF)
    if OLD_ERR in t2:
        t2 = t2.replace(OLD_ERR, NEW_ERR)
    # ตรวจ syntax ก่อนเขียนจริง
    import ast
    try:
        ast.parse(t2)
    except SyntaxError as e:
        print("FAIL: patch ทำให้ syntax พัง — ไม่เขียนไฟล์:", e)
        return 2
    if not apply:
        print("--- dry-run (syntax ผ่าน)")
        print("+ เพิ่ม deepseek() และ ENGINES = gemini, groq, deepseek")
        print("- ลบ openrouter ออกจาก chain")
        print("+ print สาเหตุ error ของ engine ที่ล้ม")
        print("รันซ้ำด้วย --apply เพื่อแก้จริง")
        return 0
    bak = P.with_suffix(".py.bak")
    shutil.copy2(P, bak)
    P.write_text(t2, encoding="utf-8")
    h = hashlib.sha256(P.read_bytes()).hexdigest()
    print(f"OK: แก้แล้ว · สำรอง {bak}\nsha256={h}")
    print("""
อัปเดต manifest ต่อ (คัดลอกทั้งบล็อก):
python3 - <<'PY'
import hashlib, json, pathlib
m = pathlib.Path("/usr/local/sbin/host_exec.manifest")
p = pathlib.Path("/root/hermes_shared/bin/research.py")
d = json.loads(m.read_text(encoding="utf-8"))
d["research.py"] = hashlib.sha256(p.read_bytes()).hexdigest()
m.write_text(json.dumps(d, indent=1), encoding="utf-8")
print("manifest updated")
PY
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
