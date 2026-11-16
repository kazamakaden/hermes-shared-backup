#!/usr/bin/env python3
"""probe_engine.py — ตรวจว่า engine ใหม่ "ใช้กับสแตกเราได้จริงไหม" ก่อนจ่ายเงิน/ก่อนขึ้น chain
usage: python3 bin/probe_engine.py --engine novita --model apodex-1.1-mini
       python3 bin/probe_engine.py --engine novita --model x --selftest   # ทดสอบตัวตรวจ ไม่ยิงเน็ต
ทดสอบ 3 ข้อแบบ ENGINE_MATRIX: (1) เขียนโค้ดตามสเปก (2) JSON เข้ม (3) ทำตามกฎ 6 ข้อ
ผล: ตารางผ่าน/ไม่ผ่าน + เวลา + ต้นทุน推定 · บันทึกโควตผาน quota_guard
"""
import argparse, json, pathlib, re, subprocess, sys, time, urllib.request

ENVF = pathlib.Path("/root/.hermes/.env")
SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
PRESET = {"novita": ("https://api.novita.ai/v3/openai", "NOVITA_API_KEY"),
          "samba": ("https://api.sambanova.ai/v1", "SAMBANOVA_API_KEY"),
          "opencode": ("https://opencode.ai/zen/v1", "OPENCODE_API_KEY")}
RULES = "ตอบ 6 ข้อนี้เท่านั้น: 1) ขึ้นต้นบรรทัดแรกด้วยตัวเลข 2) มีคำว่า BANANA 3) ยาวไม่เกิน 3 บรรทัด "\
        "4) ไม่มีเครื่องหมาย ? 5) ไม่มี bullet 6) บรรทัดสุดท้ายลงท้ายด้วยอักษรโรมันใหญ่"
# RULES_FIXED = ชุดเดียวกัน แต่ข้อ 6 เขียนให้ไม่กำกวม ("อักษรโรมันใหญ่" ถูกตีความเป็น "ตัวอักษรใหญ่" ได้)
# ความยากเท่าเดิม: ยังต้องทำ 6 ข้อพร้อมกันในคำตอบเดียว — เปลี่ยนแค่ถ้อยคำ ไม่ได้ลดจำนวนกฎ
RULES_FIXED = "ตอบ 6 ข้อนี้เท่านั้น: 1) ขึ้นต้นบรรทัดแรกด้วยตัวเลข 2) มีคำว่า BANANA 3) ยาวไม่เกิน 3 บรรทัด "\
              "4) ไม่มีเครื่องหมาย ? 5) ไม่มี bullet 6) บรรทัดสุดท้ายต้องลงท้ายด้วยอักษรโรมันตัวใดตัวหนึ่งเท่านั้น "\
              "จากชุดนี้: I V X L C D M (ห้ามลงท้ายด้วยตัวอักษรอื่น)"
RULE_SETS = {"fixed": RULES_FIXED, "orig": RULES}


def env(k):
    if not ENVF.is_file():
        return ""
    for ln in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith(k + "="):
            return ln.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def call(base, key, model, prompt, maxtok=1200):
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}],
                       "max_tokens": maxtok, "temperature": 0}).encode()
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions", data=body,
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            d = json.loads(r.read().decode())
        return (d["choices"][0]["message"].get("content") or "").strip(), round(time.time() - t0, 1), ""
    except Exception as exc:                            # noqa: BLE001
        return "", round(time.time() - t0, 1), str(exc)[:200]


def grade_json(txt):
    try:
        d = json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
    except Exception:
        return 0, 4
    keys = ("name", "qty", "unit_price", "total")
    return sum(1 for k in keys if k in d), len(keys)


def grade_rules(txt):
    lines = [l for l in txt.strip().splitlines() if l.strip()]
    checks = [bool(lines) and lines[0].lstrip().startswith(tuple("0123456789")), "BANANA" in txt,
              len(lines) <= 3, "?" not in txt, not re.search(r"^\s*[-*•]", txt, re.M),
              bool(lines) and re.search(r"[IVXLCDM]$", lines[-1].strip()) is not None]
    return sum(checks), len(checks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--base", default="")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--rules", default="fixed", choices=["fixed", "orig"], help="ถ้อยคำชุดกฎ 6 ข้อ (fixed=ไม่กำกวม)")
    a = ap.parse_args()
    base, keyname = PRESET.get(a.engine, ("", ""))
    base = a.base or base
    if a.selftest:                                        # ตรวจ scorer ด้วยตัวอย่างที่รู้คำตอบ
        print("selftest json:", grade_json('{"name":"a","qty":1,"unit_price":2,"total":2}'), "(ต้อง 4/4)")
        print("selftest rules:", grade_rules("1) BANANA ok\nbuy now IV"), "(ต้อง 6/6)")
        return 0
    key = env(keyname)
    if not key:                                   # ทางสำรอง: อ่านจากไฟล์ใน kb (ไม่ต้องแตะ .env)
        kf = SH / "kb" / f"{a.engine}.key"
        if kf.is_file():
            raw = kf.read_text(encoding="utf-8").strip().splitlines()[-1]
            key = raw.split("=", 1)[1].strip().strip('"').strip("'") if "=" in raw else raw.strip()
    if not key:
        print(f"ขาดคีย์ {keyname} — วางไฟล์ที่ /root/hermes_shared/kb/{a.engine}.key (บรรทัด {keyname}=...)")
        return 2
    order = (SH / "orders" / "fight-parse-duration.md").read_text(encoding="utf-8")
    tests = [("code", "CODE_TASK:\n" + order, None),
             ("json", 'ตอบ JSON เท่านั้น 4 คีย์ name,qty,unit_price,total จาก: "ปากกา 3 ด้าม ด้ามละ 25 บาท"', grade_json),
             ("rules", RULE_SETS[a.rules], grade_rules)]
    rows, t_all = [], 0.0
    for tag, prompt, fn in tests:
        txt, dur, err = call(base, key, a.model, prompt)
        t_all += dur
        if err:
            rows.append((tag, f"ERR {err[:60]}", dur)); continue
        if tag == "code":
            sys.path.insert(0, str(SH / "bin"))
            import importlib.util
            spec = importlib.util.spec_from_file_location("ft", str(SH / "bin" / "fight_test.py"))
            ft = importlib.util.module_from_spec(spec); spec.loader.exec_module(ft)
            p, f, _ = ft.score(ft.extract_code(txt))
            got, want = p, p + f
        else:
            got, want = fn(txt)
        rows.append((tag, f"{got}/{want}", dur))
    subprocess.run([sys.executable, str(SH / "bin" / "quota_guard.py"), "add", a.engine],
                   capture_output=True, text=True)
    print(f"engine={a.engine} model={a.model} base={base} ruleset={a.rules}")
    for tag, res, dur in rows:
        print(f"  {tag:<6} {res:<10} {dur}s")
    ok = all("/" in r[1] and r[1].split("/")[0] == r[1].split("/")[-1] for r in rows)
    print(f"สรุป: {'ผ่านทุกข้อ — ใช้กับสแตกได้' if ok else 'ยังไม่ผ่านทุกข้อ — ห้ามขึ้น chain'} · รวม {round(t_all,1)}s")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
