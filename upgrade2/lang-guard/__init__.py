"""lang-guard — ดักข้อความตอบสุดท้ายที่มีอักษรต่างภาษาหลุดปน แล้วแก้เป็นไทยล้วนก่อนส่ง

hook: transform_llm_output (รันก่อนส่งคำตอบทุกครั้ง)
  - เฉพาะ "บรรทัด" ที่มีอักษรต่างภาษา (ข้าม fenced code block) → ส่งเฉพาะบรรทัดนั้นให้ groq แปลง
  - กันตัดข้อความยาวแหว่ง: length-sanity check (ถ้าผลสั้นลงเกิน 40% หรือยังมีอักษรต่างภาษา → fallback ตัดอักษร)
  - groq timeout 8 วิ, reasoning_effort low
ปิดชั่วคราว: env LANG_GUARD_OFF=1
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import urllib.request

BAD = [
    re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]+"),   # จีน
    re.compile(r"[\u3040-\u30ff]+"),                 # ญี่ปุ่น
    re.compile(r"[\uac00-\ud7af\u1100-\u11ff]+"),    # เกาหลี
    re.compile(r"[\u0400-\u04ff]+"),                 # รัสเซีย
    re.compile(r"[\u0600-\u06ff]+"),                 # อาหรับ
    re.compile(r"[\u0590-\u05ff]+"),                 # ฮีบรู
]
CODE_FENCE = re.compile(r"(```.*?```)", re.S)
ENVF = pathlib.Path("/root/.hermes/.env")


def _off() -> bool:
    return os.environ.get("LANG_GUARD_OFF", "").strip() in {"1", "true", "yes"}


def _has_foreign(text: str) -> bool:
    return any(rx.search(text or "") for rx in BAD)


def _env_key() -> str:
    k = os.environ.get("GROQ_API_KEY", "")
    if k:
        return k
    found = ""
    try:
        for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("GROQ_API_KEY="):
                found = line.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return found


def _groq_fix(text: str) -> str:
    key = _env_key()
    if not key:
        return ""
    toks = max(800, min(4000, len(text) * 3))
    body = {
        "model": "openai/gpt-oss-120b",
        "temperature": 0.1,
        "max_tokens": toks,
        "reasoning_effort": "low",
        "messages": [
            {"role": "system",
             "content": "Rewrite the message so any Chinese, Japanese, Korean, Cyrillic, Arabic or "
                        "Hebrew words are replaced with natural Thai. Keep Thai text, English "
                        "technical terms, URLs and markdown unchanged. Output only the corrected "
                        "message, same length, no explanations."},
            {"role": "user", "content": text},
        ],
    }
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                 "User-Agent": "curl/8.5.0"},
    )
    with urllib.request.urlopen(req, timeout=8) as r:
        d = json.loads(r.read().decode("utf-8", "replace"))
    return (d["choices"][0]["message"]["content"] or "").strip()


def _strip_foreign(text: str) -> str:
    for rx in BAD:
        text = rx.sub("", text or "")
    return text


def _fix_block(block: str) -> str:
    """แก้ข้อความส่วนหนึ่ง: ลอง groq → ตรวจความยาว/ภาษาอีกครั้ง → fallback ตัดอักษร
    คง newline ท้ายบล็อกไว้เสมอ (กันบรรทัดถัดไปติดกันจน markdown พัง)"""
    trail = ""
    core = block
    while core and core[-1] in "\r\n":
        trail = core[-1] + trail
        core = core[:-1]
    if not core:
        return trail
    try:
        fixed = _groq_fix(core).strip()
    except Exception:
        fixed = ""
    ok = fixed and not _has_foreign(fixed) and len(fixed) >= len(core) * 0.6
    if not ok:
        fixed = _strip_foreign(core).rstrip()
    return fixed + trail


def _on_transform(response_text: str = "", **_: object):
    if _off() or not response_text or not _has_foreign(response_text):
        return None
    parts = CODE_FENCE.split(response_text)
    out: list[str] = []
    for idx, part in enumerate(parts):
        if idx % 2 == 1 or not _has_foreign(part):
            out.append(part)
            continue
        # รวมบรรทัดที่มีอักษรต่างภาษาติดกันเป็นก้อน แล้วส่งเฉพาะก้อนนั้นให้ groq
        lines = part.splitlines(keepends=True)
        res: list[str] = []
        buf: list[str] = []
        for ln in lines:
            if _has_foreign(ln):
                buf.append(ln)
            else:
                if buf:
                    res.append(_fix_block("".join(buf)))
                    buf = []
                res.append(ln)
        if buf:
            res.append(_fix_block("".join(buf)))
        out.append("".join(res))
    fixed_all = "".join(out)
    return None if fixed_all == response_text else fixed_all


def register(ctx) -> None:
    ctx.register_hook("transform_llm_output", _on_transform)
