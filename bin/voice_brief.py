#!/usr/bin/env python3
"""voice_brief.py — อ่านข้อความ/ไฟล์เป็นเสียงไทย (MP3) ด้วย edge-tts (ฟรี, ต้องรันด้วย Hermes python)
usage: <hermes-python> voice_brief.py <file.md|.txt> [--out x.mp3]
       <hermes-python> voice_brief.py --text "ข้อความ" [--out x.mp3]
voice: th-TH-NiwatNeural (ชาย) · th-TH-PremwadeeNeural (หญิง) เลือกด้วย --voice"""
import asyncio, os, pathlib, re, sys
sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != os.path.dirname(os.path.realpath(__file__))]
from datetime import datetime, timezone

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
OUT = SH / "out" / "voice"
MAXCH = 1600


def clean(md):
    s = md.replace("**", "").replace("__", "").replace("#", "")
    s = re.sub(r"`([^`]+)`", r"\1", s)
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"\[(.*?)\]\(.*?\)", r"\1", s)
    s = re.sub(r"[•\-]\s+", " ", s)
    return re.sub(r"\s+", " ", s).strip()[:MAXCH]


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); return 0
    voice = a[a.index("--voice") + 1] if "--voice" in a else "th-TH-NiwatNeural"
    if a[0] == "--text":
        txt = a[1]
    else:
        p = pathlib.Path(a[0])
        if not p.is_file():
            print("ไม่พบไฟล์:", p); return 1
        txt = p.read_text(encoding="utf-8", errors="replace")
    txt = clean(txt)
    if len(txt) < 20:
        print("ข้อความสั้นเกินไป"); return 1
    OUT.mkdir(parents=True, exist_ok=True)
    out = pathlib.Path(a[a.index("--out") + 1]) if "--out" in a else OUT / f"voice_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M')}.mp3"
    import edge_tts

    async def go():
        await edge_tts.Communicate(txt, voice).save(str(out))
    asyncio.run(go())
    print(f"mp3: {out} ({out.stat().st_size // 1024} KB · {len(txt)} ตัวอักษร)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
