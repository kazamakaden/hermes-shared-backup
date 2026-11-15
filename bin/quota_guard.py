#!/usr/bin/env python3
"""quota_guard.py — กันใช้ Gemini เปลือง (โควตาฟรี ~20/วัน) และเตือนเมื่อ Groq ใกล้ตัน
usage:
  python3 bin/quota_guard.py check gemini      # exit 0 = ใช้ได้, 3 = ห้ามใช้ (ให้ไป groq)
  python3 bin/quota_guard.py add gemini        # +1 หลังเรียกจริง
  python3 bin/quota_guard.py status
เก็บที่ growth/quota/<YYYY-MM-DD>.json
ลิมิตตั้งได้ผ่าน env: GEMINI_DAILY_LIMIT (default 16), GROQ_DAILY_LIMIT (default 300)
"""
import json, os, sys, pathlib, datetime

BASE = pathlib.Path("/root/hermes_shared/growth/quota")
LIMITS = {"gemini": int(os.environ.get("GEMINI_DAILY_LIMIT", "16")),
          "groq": int(os.environ.get("GROQ_DAILY_LIMIT", "300")),
          "openrouter": int(os.environ.get("OPENROUTER_DAILY_LIMIT", "200")),
          "cf": int(os.environ.get("CF_DAILY_LIMIT", "200")),
          "zai": int(os.environ.get("ZAI_DAILY_LIMIT", "300")),
          "cer": int(os.environ.get("CEREBRAS_DAILY_LIMIT", "200")),
          "gem": int(os.environ.get("GEM_DAILY_LIMIT", "45")),
          "dsh": 10 ** 9, "dsh-pro": 10 ** 9}

def day():
    return (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y-%m-%d")

def path():
    BASE.mkdir(parents=True, exist_ok=True)
    return BASE / f"{day()}.json"

def load():
    p = path()
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

def save(d):
    path().write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")

def main():
    if len(sys.argv) < 2:
        print("usage: quota_guard.py check|add|status [engine]"); return 2
    cmd = sys.argv[1]; eng = sys.argv[2] if len(sys.argv) > 2 else None
    d = load(); used = d.get(eng, 0) if eng else None
    lim = LIMITS.get(eng, 10 ** 9)
    if cmd == "check":
        if used >= lim:
            print(f"BLOCK {eng}: ใช้ {used}/{lim} วันนี้ → ไปใช้ engine ถัดไป")
            return 3
        print(f"OK {eng}: {used}/{lim}")
        return 0
    if cmd == "add":
        d[eng] = used + 1; save(d)
        print(f"{eng}: {d[eng]}/{lim}")
        return 0
    if cmd == "status":
        print(f"วันนี้ {day()}")
        for k, v in sorted(LIMITS.items()):
            if v >= 10 ** 9: continue
            print(f"  {k:11s} {d.get(k,0):3d}/{v}")
        return 0
    print("unknown command"); return 2

if __name__ == "__main__":
    sys.exit(main())
