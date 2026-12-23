#!/usr/bin/env python3
"""research.py — TEAM RESEARCH synthesis
usage: research.py <brief.md> <digest.md> [out.md]

Engines in order: gemini (CODER/RESEARCHER, 20 req/day free) -> groq (free, fast)
-> openrouter (free router). A 429 on Gemini must NOT kill a research run.
Writes the report with whichever engine answered and prints which one it was.
"""
import base64, json, os, subprocess, sys, pathlib, time

ENV = "/root/.hermes/.env"

INSTR = """=== คำสั่ง ===
เขียนรายงานวิจัยภาษาไทยจาก digest ข้างบนเท่านั้น ห้ามแต่งข้อมูลที่ไม่มีใน digest:
1) บทสรุปผู้บริหาร 3-5 บรรทัด (ระบุความมั่นใจ: สูง/กลาง/ต่ำ)
2) ข้อค้นพบสำคัญ (bullet) พร้อมอ้างอิง [url]
3) ตัวเลข/ราคา ถ้ามี
4) ข้อมูลที่ยังไม่ยืนยัน หรือข้อขัดแย้ง
5) จุดแข็ง / ข้อดี (Pros) — อย่างน้อย 2 ข้อ
6) จุดอ่อน / ข้อจำกัด / ข้อเสีย (Cons & Limitations) — อย่างน้อย 2 ข้อ ห้ามละเว้น
7) ฝ่ายเห็นต่าง (Counterpoints) — อย่างน้อย 1 ข้อ; ถ้า digest ไม่มี ให้เขียน "ยังไม่มีข้อมูลฝ่ายเห็นต่าง"
8) คำแนะนำเชิงปฏิบัติ 3 ข้อ
9) แหล่งอ้างอิงท้ายรายงาน
กติกาความสมดุล: ห้ามให้คำตอบเอียงข้างเดียว — ต้องแสดงทั้งข้อดีและข้อเสีย/ข้อจำกัดเสมอ; ถ้าข้อมูลมีแค่ด้านเดียวให้ระบุว่า "หลักฐานยังไม่พอ/อาจเอียง"
ถ้า digest ไม่มีข้อมูลของหัวข้อใด ให้เขียน "ไม่พบข้อมูล" ห้ามเดา"""


def env(key):
    """Read one key from the Hermes .env (last wins), env var takes priority."""
    v = os.environ.get(key, "").strip()
    if v:
        return v
    try:
        with open(ENV, encoding="utf-8") as fh:
            found = ""
            for line in fh:
                if line.startswith(key + "="):
                    found = line.split("=", 1)[1].strip().strip('"').strip("'")
            return found
    except FileNotFoundError:
        return ""


def curl(url, headers, body, timeout):
    """curl, never urllib: urllib hangs on this VPS (IPv6 handshake)."""
    args = ["curl", "-sS", "--max-time", str(timeout)]
    for h in headers:
        args += ["-H", h]
    args += ["-d", json.dumps(body), url]
    p = subprocess.run(args, capture_output=True, text=True)
    if not p.stdout.strip():
        raise RuntimeError(f"empty response rc={p.returncode} {p.stderr.strip()[:200]}")
    return json.loads(p.stdout)


def _cost(provider, model, usage, secs):
    try:
        subprocess.run(["python3", str(pathlib.Path(__file__).resolve().parent / "cost_log.py"), "log",
                        "--script", "research.py", "--provider", provider, "--model", model,
                        "--in", str((usage or {}).get("prompt_tokens", 0)),
                        "--out", str((usage or {}).get("completion_tokens", 0)),
                        "--ms", str(int(secs * 1000)), "--status", "ok"], capture_output=True, timeout=10)
    except Exception:
        pass


def openai_style(url, key, model, prompt, timeout):
    t0 = time.time()
    data = curl(url,
                ["Authorization: Bearer " + key, "Content-Type: application/json"],
                {"model": model, "messages": [{"role": "user", "content": prompt}]},
                timeout)
    if "choices" not in data:
        raise RuntimeError(str(data.get("error", data))[:300])
    _cost("groq" if "groq" in url else "openrouter", model, data.get("usage"), time.time() - t0)
    return data["choices"][0]["message"]["content"].strip()


def gemini(prompt):
    p = subprocess.run(["python3", "/root/hermes_shared/bin/gemini.py", "text", prompt],
                       capture_output=True, text=True, timeout=300)
    if p.returncode != 0 or not p.stdout.strip():
        raise RuntimeError((p.stderr or "empty").strip()[:300])
    return p.stdout.strip()


def groq(prompt):
    key = env("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY missing")
    return openai_style("https://api.groq.com/openai/v1/chat/completions",
                        key, env("GROQ_MODEL") or "openai/gpt-oss-120b", prompt, 170)


def openrouter(prompt):
    key = env("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY missing")
    return openai_style("https://openrouter.ai/api/v1/chat/completions",
                        key, env("OPENROUTER_MODEL") or "openrouter/free", prompt, 170)


def script_engine(name, script, prompt, timeout=240):
    """เรียก engine ที่มีสคริปต์อยู่แล้ว (cer/cf) — รับ prompt ทางไฟล์ คืนเฉพาะ stdout
    ทั้งสองสคริปต์พิมพ์ metadata ลง stderr จึงไม่ต้องกรอง """
    here = pathlib.Path(__file__).resolve().parent
    arg = pathlib.Path(f"/tmp/research_{name}_{os.getpid()}.md")
    arg.write_text(prompt, encoding="utf-8")
    try:
        p = subprocess.run(["python3", str(here / script), str(arg)],
                           capture_output=True, text=True, timeout=timeout)
    finally:
        arg.unlink(missing_ok=True)
    out = (p.stdout or "").strip()
    if p.returncode != 0 or not out:
        raise RuntimeError(f"{name} exit={p.returncode} " + (p.stderr or "empty").strip()[-200:])
    return out


def cer(prompt):
    return script_engine("cer", "cerebras_engine.py", prompt)


def cf(prompt):
    return script_engine("cf", "cf_engine.py", prompt)


def curl_json(url, key, body, timeout):
    """POST JSON คืน (dict, sec) — curl เพราะ urllib ค้างบน VPS นี้"""
    t0 = time.time()
    p = subprocess.run(["curl", "-sS", "--max-time", str(timeout), "-H", "Authorization: Bearer " + key,
                        "-H", "Content-Type: application/json", "-d", json.dumps(body), url],
                       capture_output=True, text=True)
    try:
        return json.loads(p.stdout), time.time() - t0
    except Exception:
        return {"error": p.stdout[:200]}, time.time() - t0


def deepseek(prompt):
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
    eff = None
    ef = pathlib.Path("/root/hermes_shared/growth/quota/effort.txt")
    if ef.is_file():
        raw = ef.read_text(encoding="utf-8").strip().lower()
        if raw.isdigit():
            n = int(raw)
            eff = "low" if n < 50 else ("max" if n >= 100 else "high")
        elif raw in ("low", "high", "max"):
            eff = raw
    # multimodal: ถ้ามี growth/quota/image.txt ชี้ไฟล์รูป จะแนบไปด้วย (base64 data URL)
    img_note = ""
    imgf = pathlib.Path("/root/hermes_shared/growth/quota/image.txt")
    if imgf.is_file():
        ipath = pathlib.Path(imgf.read_text(encoding="utf-8").strip())
        base = pathlib.Path("/root/hermes_shared")
        if ipath.is_file() and str(ipath.resolve()).startswith(str(base) + "/") and ipath.stat().st_size <= 8 * 1024 * 1024:
            raw = ipath.read_bytes()
            mt = "image/png" if raw[:4] == b"\x89PNG" else ("image/jpeg" if raw[:2] == b"\xff\xd8" else "image/webp")
            b64 = base64.b64encode(raw).decode()
            content = [{"type": "text", "text": prompt},
                       {"type": "image_url", "image_url": {"url": f"data:{mt};base64,{b64}"}}]
            body = {"model": model, "messages": [{"role": "user", "content": content}]}
            img_note = f" [image {ipath.name} {len(raw)}b]"
        else:
            body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    else:
        body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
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
        body["thinking"] = {"type": "disabled"}
    out, _dt = curl_json("https://api.deepseek.com/chat/completions", key, body, 600)
    if "choices" not in out:
        raise RuntimeError(str(out.get("error", out))[:300])
    _cost("deepseek", model, out.get("usage"), _dt)
    return out["choices"][0]["message"]["content"].strip()


ENGINES = [("gemini", gemini), ("groq", groq), ("cer", cer), ("cf", cf), ("deepseek", deepseek)]


def main():
    brief_p = pathlib.Path(sys.argv[1])
    digest_p = pathlib.Path(sys.argv[2])
    out = pathlib.Path(sys.argv[3] if len(sys.argv) > 3 else "/root/hermes_shared/research/report.md")
    for p in (brief_p, digest_p):
        if not p.is_file():
            raise SystemExit(f"not found: {p}")
    brief_txt = brief_p.read_text(encoding="utf-8")
    if "CODE_TASK:" in brief_txt:      # งานโค้ด: ไม่เติมรูปแบบรายงานวิจัย
        prompt = brief_txt + "\n\n=== ข้อมูลประกอบ ===\n" + digest_p.read_text(encoding="utf-8")
    else:
        prompt = (brief_txt
                  + "\n\n=== RAW WEB DIGEST (แหล่งข้อมูลจริงจาก web_extract) ===\n"
                  + digest_p.read_text(encoding="utf-8")
                  + "\n\n" + INSTR)

    try:  # ความจำระยะยาว (top ~5 แถว ≤300 tok)
        mem = subprocess.run(["python3", str(pathlib.Path(__file__).resolve().parent / "memory.py"), "context"],
                             capture_output=True, text=True, timeout=15).stdout.strip()
        if mem: prompt = mem + "\n\n" + prompt
    except Exception:
        pass

    # เคารพไฟล์ตัดโควตา: engine ที่ถึงเพดานแล้วให้ข้าม (ไม่ยิง API)
    skip = set()
    skip_f = pathlib.Path("/root/hermes_shared/growth/quota/skip.txt")
    if skip_f.is_file():
        skip = {ln.strip() for ln in skip_f.read_text(encoding="utf-8").splitlines() if ln.strip()}

    errors = []
    cb_path = str(pathlib.Path(__file__).resolve().parent / "cb.py")
    for name, fn in ENGINES:
        if name in skip:
            print(f"{name} skipped (โควตาตัด)", file=sys.stderr)
            errors.append(f"{name}: skipped (quota)")
            continue
        if subprocess.run(["python3", cb_path, "check", name], capture_output=True).returncode == 2:
            print(f"{name} skipped (circuit breaker cooldown)", file=sys.stderr)
            errors.append(f"{name}: cooldown")
            continue
        try:
            text = fn(prompt)
        except Exception as exc:                      # noqa: BLE001 - fail over, never abort
            se = str(exc)
            code = "429" if "429" in se else ("402" if "402" in se else ("401" if "401" in se else "err"))
            subprocess.run(["python3", cb_path, "fail", name, code, se[:120]], capture_output=True)
            errors.append(f"{name}: {exc}")
            print(f"{name} failed: {str(exc)[:200]}", file=sys.stderr)
            print(f"{name} failed -> next", file=sys.stderr)
            continue
        subprocess.run(["python3", cb_path, "ok", name], capture_output=True)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        # นับโควตาจริง: ไม่มีบรรทัดนี้ ตัวเลขใน quota_guard จะเป็น 0 ตลอดและเพดานรายวันไม่เคยทำงาน
        try:
            subprocess.run(["python3", str(pathlib.Path(__file__).resolve().parent / "quota_guard.py"),
                            "add", name], capture_output=True, text=True, timeout=30)
        except Exception:                                  # noqa: BLE001 - การนับห้ามทำให้งานล้ม
            pass
        print(f"report: {out} (engine={name}, {len(text)} chars, {text.count(chr(10))} lines)")
        return
    raise SystemExit("all researcher engines failed: " + " | ".join(errors))


if __name__ == "__main__":
    main()
