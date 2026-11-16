#!/usr/bin/env python3
"""samba_engine.py — SambaNova Cloud (OpenAI-compatible) · โมเดล gpt-oss-120b
usage: python3 bin/samba_engine.py <order.md>
คีย์: SAMBANOVA_API_KEY ใน /root/.hermes/.env หรือไฟล์ /root/hermes_shared/kb/samba.key
หมายเหตุที่วัดได้ (16 พ.ย. 2026): เป็น reasoning model -> คืนฟิลด์ reasoning แยกจาก content
  ถ้า max_tokens เล็ก content จะเป็น null ทั้งที่คิดถูกแล้ว => ตั้งเพดานสูง + ลองใหม่เมื่อว่าง
เพดาน: quota_guard.py check samba (200 req/วัน · $0.10/วัน ตัดที่ 80%)
"""
import json, os, pathlib, re, subprocess, sys, urllib.request

ENVF = pathlib.Path("/root/.hermes/.env")
SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
URL = "https://api.sambanova.ai/v1/chat/completions"
MODEL = os.environ.get("SAMBANOVA_MODEL", "gpt-oss-120b")
MAXTOK = [2000, 8000]          # ลองจากน้อยไปมาก: reasoning กิน budget ก่อนตอบ


def env(k):
    if ENVF.is_file():
        for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith(k + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def key():
    k = env("SAMBANOVA_API_KEY")
    if k:
        return k
    kf = SH / "kb" / "samba.key"
    if kf.is_file():
        raw = kf.read_text(encoding="utf-8").strip().splitlines()[-1]
        return raw.split("=", 1)[1].strip().strip('"').strip("'") if "=" in raw else raw.strip()
    return ""


def call(k, prompt, maxtok):
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": prompt}],
                       "max_tokens": maxtok, "temperature": 0}).encode()
    req = urllib.request.Request(URL, data=body,
                                 headers={"Authorization": "Bearer " + k, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=170) as r:
            d = json.loads(r.read().decode())
    except Exception as exc:                       # noqa: BLE001
        return "", str(exc)[:200]
    ch = d["choices"][0]
    msg = ch.get("message", {})
    txt = (msg.get("content") or "").strip()
    if txt:
        return txt, "ok"
    return "", f"content ว่าง (finish={ch.get('finish_reason')}, reasoning={len(msg.get('reasoning') or '')} ตัวอักษร)"


RULESF = SH / "guides" / "ENGINE_RULES.md"


def with_rules(prompt):
    """นำกติกากลางของทีมไปนำหน้า ORDER — วัดแล้วว่าลดการแถมคำอธิบายท้ายโค้ดเหลือ 0"""
    try:
        rules = RULESF.read_text(encoding="utf-8")
    except OSError:
        return prompt
    return f"<<<ENGINE_RULES\n{rules}\nENGINE_RULES>>>\n\n=== ORDER ===\n{prompt}"


ECHO = re.compile(r"^\s*(--\s*)?(ORDER|TYPE|TO|ROLE|WHY|JOB|INPUT|FACTS|DONE|FORMAT|CAP|REPORT)\s*:", re.I)
FENCE = re.compile(r"^\s*```.*$")


def clean(txt):
    """ตัด fence + บรรทัดที่ echo header ของ ORDER ออก (samba ชอบลอก ORDER ลงในคำตอบ)"""
    keep = []
    for line in txt.splitlines():
        if FENCE.match(line):
            continue
        if ECHO.match(line):
            continue
        keep.append(line)
    return "\n".join(keep).strip()


def main():
    order = pathlib.Path(sys.argv[1])
    prompt = with_rules(order.read_text(encoding="utf-8"))
    k = key()
    if not k:
        print("SAMBANOVA_API_KEY missing (วางที่ /root/hermes_shared/kb/samba.key)", file=sys.stderr)
        return 4
    # เพดาน 2 แกน: จำนวนคำขอ + USD (ตัดที่ 80%)
    qg = SH / "bin" / "quota_guard.py"
    if qg.is_file():
        g = subprocess.run([sys.executable, str(qg), "check", "samba"], capture_output=True, text=True)
        if g.returncode != 0:
            print("samba: ถึงเพดานวันนี้แล้ว -> ข้าม (quota_guard)", file=sys.stderr)
            return 6
    for maxtok in MAXTOK:
        txt, why = call(k, prompt, maxtok)
        if txt:
            print(clean(txt))
            print(f"--- samba model={MODEL} maxtok={maxtok}", file=sys.stderr)
            return 0
        print(f"samba: maxtok={maxtok} -> {why}", file=sys.stderr)
    print("samba: ไม่ได้คำตอบ", file=sys.stderr)
    return 5


if __name__ == "__main__":
    sys.exit(main())
