#!/usr/bin/env python3
"""thaillm.py — ThaiLLM (thaillm.or.th) client, OpenAI-compatible, ฟรี

ใช้:
  python3 bin/thaillm.py chat "คำถาม"
  python3 bin/thaillm.py proof --file draft.txt          # ปรับภาษาไทยให้อ่านง่าย (คงตัวเลขเดิม)
  echo "ข้อความ" | python3 bin/thaillm.py proof
  python3 bin/thaillm.py models
  ... เพิ่ม --model <id> เพื่อบังคับโมเดล / --raw เพื่อไม่กรอง <think>

คีย์: env THAILLM_API_KEY หรือไฟล์ /root/.thaillm_key
โมเดลที่ทดสอบแล้ว (18 พ.ย. 2569): Typhoon-S-ThaiLLM-8B-Instruct เร็ว ~2 วิ และไม่มี tag คิด;
qwen3.6-35b-a3b ตอบ 504 บ่อย — อย่าใช้เป็นตัวหลัก
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

BASE = os.environ.get("THAILLM_BASE", "https://api.thaillm.or.th/v1")
CHAIN = ["Typhoon-S-ThaiLLM-8B-Instruct",
         "OpenThaiGPT-ThaiLLM-8B-Instruct-v7.2",
         "THaLLE-0.2-ThaiLLM-8B-fa",
         "Pathumma-ThaiLLM-qwen3-8b-think-3.0.0"]
PROOF_SYS = ("คุณเป็นบรรณาธิการภาษาไทย ปรับข้อความให้กระชับ ถูกหลักภาษา และอ่านง่ายขึ้น "
             "สำหรับรายงานของนักศึกษา ห้ามเปลี่ยนตัวเลข ห้ามเพิ่มข้อเท็จจริงใหม่ "
             "ห้ามใช้คำโฆษณา ตอบเฉพาะข้อความที่ปรับแล้ว ไม่ต้องอธิบาย")


def api_key():
    k = os.environ.get("THAILLM_API_KEY")
    if k:
        return k.strip()
    for p in ("/root/.thaillm_key", os.path.expanduser("~/.thaillm_key")):
        if os.path.exists(p):
            return open(p).read().strip()
    sys.exit("ไม่มีคีย์: ใส่ env THAILLM_API_KEY หรือเขียนไฟล์ /root/.thaillm_key")


def post(path, payload, key, timeout=120):
    req = urllib.request.Request(
        BASE + path, data=json.dumps(payload).encode(),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                 "Accept": "application/json", "User-Agent": "curl/8.5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def strip_think(txt):
    out, buf = [], txt
    while "<think" in buf:
        i = buf.find("<think")
        j = buf.find(">", i)
        k = buf.find("</think", j)
        if k < 0:
            buf = buf[:i]
            break
        out.append(buf[:i])
        buf = buf[buf.find(">", k) + 1:]
    out.append(buf)
    return "".join(out).strip()


def ask(prompt, model=None, raw=False, system=None, max_tokens=1200):
    key = api_key()
    models = [model] if model else CHAIN
    msgs = ([{"role": "system", "content": system}] if system else []) + \
           [{"role": "user", "content": prompt}]
    last = "?"
    for m in models:
        t0 = time.time()
        try:
            d = post("/chat/completions", {"model": m, "messages": msgs,
                                           "temperature": 0.3, "max_tokens": max_tokens}, key)
            txt = d["choices"][0]["message"]["content"]
            if not raw:
                txt = strip_think(txt)
            u = d.get("usage") or {}
            return {"model": m, "seconds": round(time.time() - t0, 1),
                    "tokens": u.get("total_tokens"), "text": txt}
        except urllib.error.HTTPError as e:
            last = "HTTP %s (%s)" % (e.code, m)
        except Exception as e:  # timeout / network
            last = "%s (%s)" % (e, m)
    sys.exit("ทุกโมเดลล้มเหลว: " + last)


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    cmd, rest = args[0], args[1:]
    model = raw = None
    file = None
    keep = []
    i = 0
    while i < len(rest):
        if rest[i] == "--model":
            model = rest[i + 1]; i += 2
        elif rest[i] == "--raw":
            raw = True; i += 1
        elif rest[i] == "--file":
            file = rest[i + 1]; i += 2
        else:
            keep.append(rest[i]); i += 1
    text = open(file, encoding="utf-8").read() if file else \
        (" ".join(keep) if keep else ("" if sys.stdin.isatty() else sys.stdin.read()))

    if cmd == "models":
        key = api_key()
        req = urllib.request.Request(BASE + "/models", headers={
            "Authorization": "Bearer " + key, "User-Agent": "curl/8.5.0"})
        with urllib.request.urlopen(req, timeout=40) as r:
            d = json.load(r)
        for m in d["data"]:
            print("%-40s %s" % (m["id"], m.get("owned_by")))
        return
    if cmd not in ("chat", "proof"):
        sys.exit(__doc__)
    if not text.strip():
        sys.exit("ไม่มีข้อความเข้า (ใช้ argument, --file, หรือ stdin)")

    prompt = text if cmd == "chat" else \
        "ปรับข้อความต่อไปนี้:\n\n" + text
    system = None if cmd == "chat" else PROOF_SYS
    r = ask(prompt, model=model, raw=bool(raw), system=system)
    print(r["text"])
    print("\n[%s · %.1fs · %s tokens]" % (r["model"], r["seconds"], r["tokens"]), file=sys.stderr)


if __name__ == "__main__":
    main()
