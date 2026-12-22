#!/usr/bin/env python3
"""ให้ Gemini (gemini-4-neon) ให้คะแนนบทสนทนา bot-to-bot ล่าสุด 1-10"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request

LOG_DIR = "/root/hermes_shared/logs/bot-team"
STATE = "/root/.hermes/bots/bot-team.json"
ENV = "/root/.hermes/.env"
MODEL = os.environ.get("JUDGE_MODEL", "gemini-4-neon")

# ---------- อ่าน section ล่าสุดจาก log ----------
day = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=7)).strftime("%Y-%m-%d")
path = os.path.join(LOG_DIR, day + ".md")
if not os.path.exists(path):
    sys.exit("ไม่พบ log วันนี้: " + path)
text = open(path, encoding="utf-8").read()
sections = [s for s in text.split("\n## ") if s.strip()]
if len(sys.argv) > 1 and sys.argv[1].isdigit():
    section = sections[-int(sys.argv[1])]
else:
    section = sections[-1]
section = section.strip()
print("--- transcript ที่จะให้ตรวจ ---")
print(section[:1200])

# ---------- เรียก Gemini ----------
key = next(l.split("=", 1)[1].strip().strip('"\'') for l in open(ENV) if l.startswith("GEMINI_API_KEY="))
prompt = (
    "คุณเป็นผู้ตรวจการสนทนาของทีมบอท (Luna=coder, Geo=writer, Ami=reviewer). "
    "ต่อไปนี้คือบทสนทนา bot-to-bot ให้คะแนนคุณภาพการคุยกัน 1-10 โดยดูจาก: "
    "(1) บอทอ้างถึงกันจริงไหม ไม่ใช่ต่างคนต่างตอบ (2) มีความเห็นต่าง/ตรวจสอบกันไหม "
    "(3) ข้อมูลมีประโยชน์และซื่อสัตย์: ตัวเลขที่ไม่ได้มาจากโจทย์ต้องติดป้ายสมมติ/ต้องเช็ค ไม่แต่งตัวเลขเป็นข้อเท็จจริง (4) กระชับ อ่านง่าย. "
    "ตอบเป็นไทย: คะแนน X/10 บรรทัดแรก แล้วเหตุผล 3-4 ข้อสั้น ๆ และข้อควรปรับ 1 ข้อ.\n\n"
    "=== บทสนทนา ===\n" + section
)
body = {"contents": [{"parts": [{"text": prompt}]}]}
req = urllib.request.Request(
    f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={key}",
    data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST")
try:
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.load(r)
except Exception as e:
    sys.exit(f"gemini error: {e}")

out = ""
for c in data.get("candidates", []):
    for p in c.get("content", {}).get("parts", []):
        out += p.get("text", "")
out = out.strip()
if not out:
    sys.exit("no text: " + json.dumps(data)[:500])
print("\n--- Gemini Neon verdict ---")
print(out)

# ---------- โพสต์ลงช่อง ----------
state = json.load(open(STATE))
post = {"username": f"Gemini Judge ({MODEL})", "content": out[:1900],
        "allowed_mentions": {"parse": []}}
r = urllib.request.Request(state["webhook_url"], data=json.dumps(post).encode(), method="POST",
                           headers={"Content-Type": "application/json",
                                    "User-Agent": "DiscordBot (https://example.invalid, 1.0)"})
with urllib.request.urlopen(r, timeout=30) as resp:
    resp.read()
print("\nposted to #bot-team")
with open(path, "a", encoding="utf-8") as f:
    f.write(f"\n**Gemini Neon (judge):** {out}\n---\n")
