#!/usr/bin/env python3
"""rename_agents.py — เปลี่ยนชื่อบทจาก "ชื่อคน" เป็น "ชื่อโมเดล" ใน agents/*.md + ทะเบียนกลาง
Kamin 15 พ.ย. 2026: "remove role them name ... change it be model name"
รัน: python3 bin/rename_agents.py [--dry]
"""
import argparse, os, pathlib, re

BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))
AG = BASE / "agents"

# ที่นั่ง -> โมเดลที่ผูกจริง (หลัง FIRE LIST 15 พ.ย.)
MODEL = {
    "PLANNER": "deepseek-flash",
    "CODER": "gemini-4-hydrogen",
    "WORKER": "groq/gpt-oss-120b",
    "ADVISOR": "dsh-pro/deepseek-v4-pro",
    "GROQ": "groq/gpt-oss-120b",
    "OPENROUTER": "RETIRED",
    "IMAGE": "pollinations/cf-flux",
    "GOOGLE": "gws-oauth",
    "BRAVE": "brave-search-api",
    "SANDBOX": "docker",
    "RESEARCHER": "gemini(research.py)",
    "DEEP-RESEARCH": "BLOCKED",
    "PERSONAL": "per-engine",
    "WRITER": "groq→gemini",
    "HEAD LEADER": "gemini(research.py)",
    "HEAD CODING": "groq/gpt-oss-120b",
    "CER": "cerebras",
    "CF": "cloudflare-workers-ai",
    "ZAI": "zai/glm-4.5-flash",
}

# ชื่อคน -> โมเดล (เรียงยาวก่อน กันแทนที่ผิด)
NAMES = [
    ("David Ogilvy", "deepseek-flash"), ("Simon Sinek", "deepseek-flash"),
    ("Gary Halbert", "groq→gemini"), ("Rob Pike", "gemini-4-hydrogen"),
    ("W. Edwards Deming", "groq/gpt-oss-120b"), ("Charlie Munger", "dsh-pro/deepseek-v4-pro"),
    ("Usain Bolt", "groq/gpt-oss-120b"), ("Ernest Shackleton", "RETIRED"),
    ("Ansel Adams", "pollinations/cf-flux"), ("David Allen", "gws-oauth"),
    ("Eugene Garfield", "brave-search-api"), ("Kelly Johnson", "docker"),
    ("Barbara Minto", "gemini(research.py)"), ("Vannevar Bush", "BLOCKED"),
    ("Alexandra Horowitz", "per-engine"),
    ("Ogilvy", "deepseek-flash"), ("Sinek", "deepseek-flash"), ("Halbert", "groq→gemini"),
    ("Deming", "groq/gpt-oss-120b"), ("Munger", "dsh-pro/deepseek-v4-pro"),
    ("Shackleton", "RETIRED"), ("Garfield", "brave-search-api"), ("Minto", "gemini(research.py)"),
]

def seat_of(path):
    stem = path.stem
    m = re.match(r"^(\d+)_(.+)$", stem)
    if m:
        return m.group(2).replace("_", " ").replace("-", "-").upper()
    m = re.match(r"^H\d+_(.+)$", stem)
    if m:
        return m.group(1).replace("_", " ").upper()
    m = re.match(r"^E_(.+)$", stem)
    if m:
        return m.group(1).upper()
    return stem.upper()


def clean(text, seat):
    model = MODEL.get(seat, "model")
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("# "):
            head = ln.split("—")[0].strip() if "—" in ln else ln.strip()
            lines[i] = f"{head} — {model}"
            break
    text = "\n".join(lines) + ("\n" if text.endswith("\n") else "")
    text = re.sub(r"\|\s*คนจริงที่รับบท\s*\|[^|]*\|", f"| โมเดลที่ผูก | {model} |", text)
    text = re.sub(r"role be [^—\n]+—", f"role = {seat.title()} ({model}) —", text)
    for name, repl in NAMES:
        text = text.replace(name, repl)
    text = re.sub(r"—\s*—", "—", text)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    changed = []
    for p in sorted(AG.glob("*.md")):
        seat = seat_of(p)
        old = p.read_text(encoding="utf-8")
        new = clean(old, seat)
        if new != old:
            changed.append(p.name)
            if not a.dry:
                p.write_text(new, encoding="utf-8")
    print(("DRY " if a.dry else "") + f"เปลี่ยน {len(changed)}/{len(list(AG.glob('*.md')))} ไฟล์")
    for c in changed:
        print(" -", c)


if __name__ == "__main__":
    main()
