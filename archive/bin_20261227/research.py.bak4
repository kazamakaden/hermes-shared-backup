#!/usr/bin/env python3
"""research.py — TEAM RESEARCH synthesis
usage: research.py <brief.md> <digest.md> [out.md]

Engines in order: gemini (CODER/RESEARCHER, 20 req/day free) -> groq (free, fast)
-> openrouter (free router). A 429 on Gemini must NOT kill a research run.
Writes the report with whichever engine answered and prints which one it was.
"""
import json, os, subprocess, sys, pathlib

ENV = "/root/.hermes/.env"

INSTR = """=== คำสั่ง ===
เขียนรายงานวิจัยภาษาไทยจาก digest ข้างบนเท่านั้น ห้ามแต่งข้อมูลที่ไม่มีใน digest:
1) บทสรุปผู้บริหาร 3-5 บรรทัด
2) ข้อค้นพบสำคัญ (bullet) พร้อมอ้างอิง [url]
3) ตัวเลข/ราคา ถ้ามี
4) ข้อมูลที่ยังไม่ยืนยัน หรือข้อขัดแย้ง
5) คำแนะนำเชิงปฏิบัติ 3 ข้อ
6) แหล่งอ้างอิงท้ายรายงาน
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


def openai_style(url, key, model, prompt, timeout):
    data = curl(url,
                ["Authorization: Bearer " + key, "Content-Type: application/json"],
                {"model": model, "messages": [{"role": "user", "content": prompt}]},
                timeout)
    if "choices" not in data:
        raise RuntimeError(str(data.get("error", data))[:300])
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
    return openai_style("https://api.deepseek.com/chat/completions",
                        key, model, prompt, 240)


ENGINES = [("gemini", gemini), ("groq", groq), ("deepseek", deepseek)]  # openrouter ถูกปลด


def main():
    brief_p = pathlib.Path(sys.argv[1])
    digest_p = pathlib.Path(sys.argv[2])
    out = pathlib.Path(sys.argv[3] if len(sys.argv) > 3 else "/root/hermes_shared/research/report.md")
    for p in (brief_p, digest_p):
        if not p.is_file():
            raise SystemExit(f"not found: {p}")
    prompt = (brief_p.read_text(encoding="utf-8")
              + "\n\n=== RAW WEB DIGEST (แหล่งข้อมูลจริงจาก web_extract) ===\n"
              + digest_p.read_text(encoding="utf-8")
              + "\n\n" + INSTR)

    # เคารพไฟล์ตัดโควตา: engine ที่ถึงเพดานแล้วให้ข้าม (ไม่ยิง API)
    skip = set()
    skip_f = pathlib.Path("/root/hermes_shared/growth/quota/skip.txt")
    if skip_f.is_file():
        skip = {ln.strip() for ln in skip_f.read_text(encoding="utf-8").splitlines() if ln.strip()}

    errors = []
    for name, fn in ENGINES:
        if name in skip:
            print(f"{name} skipped (โควตาตัด)", file=sys.stderr)
            errors.append(f"{name}: skipped (quota)")
            continue
        try:
            text = fn(prompt)
        except Exception as exc:                      # noqa: BLE001 - fail over, never abort
            errors.append(f"{name}: {exc}")
            print(f"{name} failed: {str(exc)[:200]}", file=sys.stderr)
            print(f"{name} failed -> next", file=sys.stderr)
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"report: {out} (engine={name}, {len(text)} chars, {text.count(chr(10))} lines)")
        return
    raise SystemExit("all researcher engines failed: " + " | ".join(errors))


if __name__ == "__main__":
    main()
