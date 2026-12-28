#!/usr/bin/env python3
"""patch_research_effort.py — รันบน HOST (root) · เพิ่ม 2 ความสามารถให้ research.py
  1) ส่ง reasoning_effort ให้ DeepSeek (อ่าน growth/quota/effort.txt : 1-100)
  2) งานโค้ด: ถ้า brief มีคำว่า CODE_TASK: จะไม่เติมรูปแบบรายงานวิจัย (ตอบโค้ดตรง ๆ)
usage: python3 /root/hermes_shared/bin/patch_research_effort.py [--apply] [--path FILE]
"""
import hashlib, pathlib, shutil, sys

P = pathlib.Path("/root/hermes_shared/bin/research.py")
if "--path" in sys.argv:
    P = pathlib.Path(sys.argv[sys.argv.index("--path") + 1])

OLD_DS = '    return openai_style("https://api.deepseek.com/chat/completions",\n                        key, model, prompt, 240)'

NEW_DS = '''    eff = None
    ef = pathlib.Path("/root/hermes_shared/growth/quota/effort.txt")
    if ef.is_file():
        raw = ef.read_text(encoding="utf-8").strip().lower()
        if raw.isdigit():
            eff = int(raw)
    body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    if eff is not None:
        body["reasoning_effort"] = eff
    out, _dt = curl_json("https://api.deepseek.com/chat/completions", key, body, 600)
    if "choices" not in out:
        raise RuntimeError(str(out.get("error", out))[:300])
    return out["choices"][0]["message"]["content"].strip()'''

HELPER = '''def curl_json(url, key, body, timeout):
    """POST JSON คืน (dict, sec) — curl เพราะ urllib ค้างบน VPS นี้"""
    t0 = time.time()
    p = subprocess.run(["curl", "-sS", "--max-time", str(timeout), "-H", "Authorization: Bearer " + key,
                        "-H", "Content-Type: application/json", "-d", json.dumps(body), url],
                       capture_output=True, text=True)
    try:
        return json.loads(p.stdout), time.time() - t0
    except Exception:
        return {"error": p.stdout[:200]}, time.time() - t0


'''

OLD_PROMPT = '''    prompt = (brief_p.read_text(encoding="utf-8")
              + "\\n\\n=== RAW WEB DIGEST (แหล่งข้อมูลจริงจาก web_extract) ===\\n"
              + digest_p.read_text(encoding="utf-8")
              + "\\n\\n" + INSTR)'''

NEW_PROMPT = '''    brief_txt = brief_p.read_text(encoding="utf-8")
    if "CODE_TASK:" in brief_txt:      # งานโค้ด: ไม่เติมรูปแบบรายงานวิจัย
        prompt = brief_txt + "\\n\\n=== ข้อมูลประกอบ ===\\n" + digest_p.read_text(encoding="utf-8")
    else:
        prompt = (brief_txt
                  + "\\n\\n=== RAW WEB DIGEST (แหล่งข้อมูลจริงจาก web_extract) ===\\n"
                  + digest_p.read_text(encoding="utf-8")
                  + "\\n\\n" + INSTR)'''


def main():
    apply = "--apply" in sys.argv
    t = P.read_text(encoding="utf-8")
    if OLD_DS not in t:
        print("SKIP: ไม่พบจุดเชื่อม deepseek() (อาจแก้แล้ว)")
        return 1
    t2 = t.replace(OLD_DS, NEW_DS)
    if "def curl_json(" not in t2:
        t2 = t2.replace("def deepseek(prompt):", HELPER + "def deepseek(prompt):")
    if OLD_PROMPT in t2:
        t2 = t2.replace(OLD_PROMPT, NEW_PROMPT)
    else:
        print("WARN: ไม่พบจุดสร้าง prompt — ข้ามส่วน CODE_TASK")

    import ast
    try:
        ast.parse(t2)
    except SyntaxError as e:
        print("FAIL: syntax จะพัง — ไม่เขียน:", e)
        return 2
    if not apply:
        print("--- dry-run: เพิ่ม reasoning_effort + CODE_TASK bypass (syntax ผ่าน)")
        return 0
    shutil.copy2(P, P.with_suffix(".py.bak4"))
    P.write_text(t2, encoding="utf-8")
    print(f"OK · sha256={hashlib.sha256(P.read_bytes()).hexdigest()}")
    print("""
อัปเดต manifest (คัดลอกทั้งบรรทัด):
chmod 600 /usr/local/sbin/host_exec.manifest && python3 -c "import hashlib,json,pathlib;mp=pathlib.Path('/usr/local/sbin/host_exec.manifest');rp=pathlib.Path('/root/hermes_shared/bin/research.py');d=json.loads(mp.read_text());d['research.py']=hashlib.sha256(rp.read_bytes()).hexdigest();mp.write_text(json.dumps(d,indent=1));print('manifest ->',d['research.py'])" && chmod 400 /usr/local/sbin/host_exec.manifest
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
