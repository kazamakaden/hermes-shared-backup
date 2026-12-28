#!/usr/bin/env python3
"""patch_research_limits.py — รันบน HOST: เพิ่มการคุม token ให้ deepseek()
  1) max_tokens จาก growth/quota/maxtok.txt (เช่น 900 = คำตอบสั้น ไม่ฟุ่มเฟือย)
  2) ปิด thinking จาก growth/quota/thinking.txt = off  → {"thinking":{"type":"disabled"}}
หมายเหตุ: DeepSeek ไม่มีระดับ "medium" จริง — medium/high/xhigh ถูกแปลงเป็น high หมด
          วิธีทำให้ "กลาง ๆ แต่ไม่กิน token" = effort low + max_tokens cap
usage: python3 /root/hermes_shared/bin/patch_research_limits.py [--apply] [--path FILE]
"""
import hashlib, pathlib, shutil, sys

P = pathlib.Path("/root/hermes_shared/bin/research.py")
if "--path" in sys.argv:
    P = pathlib.Path(sys.argv[sys.argv.index("--path") + 1])

OLD = '''    body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    if eff is not None:
        body["reasoning_effort"] = eff'''

NEW = '''    body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    if eff is not None:
        body["reasoning_effort"] = eff
    # max_tokens: คุมความยาวคำตอบ (ลด token ขาออก)
    mtf = pathlib.Path("/root/hermes_shared/growth/quota/maxtok.txt")
    if mtf.is_file():
        rawn = mtf.read_text(encoding="utf-8").strip()
        if rawn.isdigit() and int(rawn) > 0:
            body["max_tokens"] = int(rawn)
    # thinking off: ประหยัดสุด (คุณภาพงานคิดยากจะตก)
    tf = pathlib.Path("/root/hermes_shared/growth/quota/thinking.txt")
    if tf.is_file() and tf.read_text(encoding="utf-8").strip().lower() in ("off", "disabled", "0"):
        body["thinking"] = {"type": "disabled"}'''


def main():
    apply = "--apply" in sys.argv
    t = P.read_text(encoding="utf-8")
    if OLD not in t:
        print("SKIP: ไม่พบบล็อก body เดิม (อาจแก้แล้ว)")
        return 1
    t2 = t.replace(OLD, NEW)
    import ast
    try:
        ast.parse(t2)
    except SyntaxError as e:
        print("FAIL: syntax จะพัง — ไม่เขียน:", e)
        return 2
    if not apply:
        print("--- dry-run: เพิ่ม max_tokens (maxtok.txt) + ปิด thinking (thinking.txt=off)")
        return 0
    shutil.copy2(P, P.with_suffix(".py.bak7"))
    P.write_text(t2, encoding="utf-8")
    print(f"OK · sha256={hashlib.sha256(P.read_bytes()).hexdigest()}")
    print("""
อัปเดต manifest:
chmod 600 /usr/local/sbin/host_exec.manifest && python3 -c "import hashlib,json,pathlib;mp=pathlib.Path('/usr/local/sbin/host_exec.manifest');rp=pathlib.Path('/root/hermes_shared/bin/research.py');d=json.loads(mp.read_text());d['research.py']=hashlib.sha256(rp.read_bytes()).hexdigest();mp.write_text(json.dumps(d,indent=1));print('manifest ->',d['research.py'])" && chmod 400 /usr/local/sbin/host_exec.manifest
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
