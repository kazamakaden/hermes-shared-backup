"""lang-guard — ดักข้อความตอบสุดท้ายที่มีอักษรต่างภาษาหลุดปน แล้วแก้เป็นไทยล้วนก่อนส่ง

hook: transform_llm_output (รันก่อนส่งคำตอบทุกครั้ง)
  - ตรวจอักษร จีน/ญี่ปุ่น/เกาหลี/รัสเซีย/อาหรับ/ฮีบรู ปนในข้อความ
  - ถ้าพบ → ขอ groq (ฟรี) แปลงเป็นไทยล้วน (timeout 8 วิ)
  - ถ้า groq ล้ม/ไม่เปลี่ยน → ตัดอักษรต่างภาษาออก (fallback)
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
    body = {
        "model": "openai/gpt-oss-120b",
        "temperature": 0.1,
        "max_tokens": 1500,
        "messages": [
            {"role": "system",
             "content": "Rewrite the message so any Chinese, Japanese, Korean, Cyrillic, Arabic or "
                        "Hebrew words are replaced with natural Thai. Keep Thai text, English "
                        "technical terms, code blocks, URLs and markdown unchanged. "
                        "Output only the corrected message, no explanations."},
            {"role": "user", "content": text[:6000]},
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


def _on_transform(response_text: str = "", **_: object):
    if _off() or not response_text or not _has_foreign(response_text):
        return None
    try:
        fixed = _groq_fix(response_text)
        if fixed and not _has_foreign(fixed):
            return fixed
    except Exception:
        pass
    return _strip_foreign(response_text)


def register(ctx) -> None:
    ctx.register_hook("transform_llm_output", _on_transform)
