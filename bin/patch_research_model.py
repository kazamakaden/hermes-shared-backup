#!/usr/bin/env python3
"""patch_research_model.py — รันบน HOST (root): ให้ research.py เลือกโมเดล deepseek ได้ตามชั้นงาน
อ่าน growth/quota/model.txt (เขียนโดย tier_route.py): 'deepseek-v4-pro' สำหรับงานใหญ่, 'deepseek-chat' สำหรับงานทั่วไป
ทำต่อจาก patch_research_engines.py + patch_research_quota.py
usage: python3 /root/hermes_shared/bin/patch_research_model.py [--apply] [--path FILE]
"""
import hashlib, pathlib, shutil, sys

P = pathlib.Path("/root/hermes_shared/bin/research.py")
if "--path" in sys.argv:
    P = pathlib.Path(sys.argv[sys.argv.index("--path") + 1])

OLD = '''def deepseek(prompt):
    """ตัวสำรองสุดท้าย: DeepSeek (คีย์มีอยู่แล้ว, ถูกและเสถียร)"""
    key = env("DEEPSEEK_API_KEY")
    if not key:
        raise RuntimeError("DEEPSEEK_API_KEY missing")
    return openai_style("https://api.deepseek.com/chat/completions",
                        key, env("DEEPSEEK_MODEL") or "deepseek-chat", prompt, 170)'''

NEW = '''def deepseek(prompt):
    """ตัวสำรองสุดท้าย: DeepSeek — เลือกโมเดลตามชั้นงานจาก growth/quota/model.txt"""
    key = env("DEEPSEEK_API_KEY")
    if not key:
        raise RuntimeError("DEEPSEEK_API_KEY missing")
    model = env("DEEPSEEK_MODEL") or "deepseek-chat"
    mf = pathlib.Path("/root/hermes_shared/growth/quota/model.txt")
    if mf.is_file():
        want = mf.read_text(encoding="utf-8").strip()
        if want:
            model = want
    return openai_style("https://api.deepseek.com/chat/completions",
                        key, model, prompt, 240)'''


def main():
    apply = "--apply" in sys.argv
    t = P.read_text(encoding="utf-8")
    if OLD not in t:
        print("SKIP: ไม่พบฟังก์ชัน deepseek แบบเดิม (อาจแก้แล้ว)")
        return 1
    t2 = t.replace(OLD, NEW)
    import ast
    try:
        ast.parse(t2)
    except SyntaxError as e:
        print("FAIL: syntax จะพัง — ไม่เขียน:", e)
        return 2
    if not apply:
        print("--- dry-run (syntax ผ่าน): deepseek() จะอ่านโมเดลจาก growth/quota/model.txt + timeout 240s")
        return 0
    shutil.copy2(P, P.with_suffix(".py.bak3"))
    P.write_text(t2, encoding="utf-8")
    print(f"OK · sha256={hashlib.sha256(P.read_bytes()).hexdigest()}")
    print("""
อัปเดต manifest:
chmod 600 /usr/local/sbin/host_exec.manifest && python3 -c "import hashlib,json,pathlib;mp=pathlib.Path('/usr/local/sbin/host_exec.manifest');rp=pathlib.Path('/root/hermes_shared/bin/research.py');d=json.loads(mp.read_text());d['research.py']=hashlib.sha256(rp.read_bytes()).hexdigest();mp.write_text(json.dumps(d,indent=1));print('manifest ->',d['research.py'])" && chmod 400 /usr/local/sbin/host_exec.manifest
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
