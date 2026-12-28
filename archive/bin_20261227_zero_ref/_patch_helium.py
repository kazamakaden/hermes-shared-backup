#!/usr/bin/env python3
"""_patch_helium.py — สลับทีมโค้ดไป Gemini Helium (ฟรี) และถอด DeepSeek ออกจากทีมโค้ด (Kamin 20 ธ.ค. 2569)"""
import pathlib

B = pathlib.Path("/root/hermes_shared")
CHANGES = []


def edit(rel, pairs, required=True):
    p = B / rel
    s = p.read_text(encoding="utf-8")
    orig = s
    for old, new in pairs:
        if old not in s:
            if required:
                raise SystemExit(f"NOT FOUND in {rel}: {old[:70]!r}")
            continue
        s = s.replace(old, new, 1)
    if s != orig:
        p.write_text(s, encoding="utf-8")
        CHANGES.append(rel)


# 1) gemini.py — default model -> gemini-helium
edit("bin/gemini.py", [
    ('def text(prompt, model="gemini-4-hydrogen"):', 'def text(prompt, model="gemini-helium"):'),
    ('sys.argv[3] if len(sys.argv) > 3 else "gemini-4-hydrogen"', 'sys.argv[3] if len(sys.argv) > 3 else "gemini-helium"'),
])

# 2) dead.txt — drop stale gemini line (helium works, tested 200 OK)
p = B / "growth/quota/dead.txt"
lines = [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
new = [l for l in lines if not l.startswith("gemini|")]
if new != lines:
    p.write_text("\n".join(new) + "\n", encoding="utf-8")
    CHANGES.append("growth/quota/dead.txt")

# 3) route.sh — coding/small kinds -> gemini(helium); drop deepseek fallbacks/chains
edit("bin/route.sh", [
    ("    code|impl|function|short|free|backup|cheap|rename|format|summarize|classify) ENGINE=groq ;;",
     "    # --- Helium (Kamin 20 ธ.ค.): งานโค้ด/งานเล็ก -> Gemini Helium (ฟรี) ---\n"
     "    code|impl|function|short|free|backup|cheap|rename|format|summarize|classify) ENGINE=gemini ;;"),
    ("    # --- FRONTEND (Kamin 16 พ.ย.): gemini-4-hydrogen · ถ้า gemini ตาย/ไม่ตอบ -> deepseek-v4-pro อัตโนมัติ ---",
     "    # --- FRONTEND (Kamin 20 ธ.ค.): Gemini Helium · ถ้า gemini ตาย/ไม่ตอบ -> groq ---"),
    ("    deep|design|review|arch|audit) ENGINE=dsh-pro ;;",
     "    deep|design|review|arch|audit) ENGINE=gemini ;;"),
    ('if [ "${FE:-0}" = "1" ] && is_dead "gemini"; then\n  echo "[route] FRONTEND: gemini ไม่ตอบ/ติด dead list -> ใช้ deepseek-v4-pro"\n  ENGINE=dsh-pro\nfi',
     'if [ "${FE:-0}" = "1" ] && is_dead "gemini"; then\n  echo "[route] FRONTEND: gemini ไม่ตอบ/ติด dead list -> ใช้ groq"\n  ENGINE=groq\nfi'),
    ('  gemini)     if [ "${FE:-0}" = "1" ]; then CHAIN="gemini dsh-pro"; else CHAIN="gemini groq zai cf openrouter"; fi ;;',
     '  gemini)     CHAIN="gemini groq cf" ;;'),
    ('  dsh-pro)    if [ "${FE:-0}" = "1" ]; then CHAIN="dsh-pro gemini"; else CHAIN="dsh-pro dsh"; fi ;;',
     '  dsh-pro)    CHAIN="gemini groq" ;;'),
    ('  dsh)        CHAIN="dsh dsh-pro" ;;',
     '  dsh)        CHAIN="gemini groq" ;;'),
    ('  dsh-pro)    CHAIN="dsh-pro dsh" ;;',
     '  dsh-pro)    CHAIN="gemini groq" ;;'),
    ('    dsh|dsh-pro|deepseek*|samba) ENGINE="groq"; echo "[route] PAID_DISABLED -> engine เปลี่ยนเป็น groq" ;;',
     '    dsh|dsh-pro|deepseek*|samba) ENGINE="gemini"; echo "[route] PAID_DISABLED -> engine เปลี่ยนเป็น gemini(Helium)" ;;'),
    ("if [ \"${PAID_DISABLED:-0}\" = \"1\" ]; then CHAIN=\"$(echo \"$CHAIN\" | tr ' ' '\\n' | grep -vE '^(dsh|dsh-pro|samba)$' | tr '\\n' ' ')\"; CHAIN=\"${CHAIN% }\"; fi",
     "if [ \"${PAID_DISABLED:-0}\" = \"1\" ]; then CHAIN=\"$(echo \"$CHAIN\" | tr ' ' '\\n' | grep -vE '^(dsh|dsh-pro|samba)$' | tr '\\n' ' ')\"; CHAIN=\"${CHAIN% }\"; fi"),
], required=True)

# 4) role_route.py — coder/reason/research/writer prefer Helium, no deepseek
edit("bin/role_route.py", [
    ('    "writer":   {"skip": [], "model": "deepseek-flash", "why": "เขียน: gemini → groq → deepseek (gemini ตายเมื่อไหร่ groq รับงานทันที)"},',
     '    "writer":   {"skip": ["deepseek"], "model": "gemini-helium", "why": "เขียน: gemini(Helium) → groq (deepseek ออกจากทีม 20 ธ.ค.)"},'),
    ('    "coder":    {"skip": ["gemini"], "model": "deepseek-flash", "why": "โค้ด: groq ก่อน → flash (Gemini กฎซ้อนพลาดบ่อย)"},',
     '    "coder":    {"skip": ["deepseek"], "model": "gemini-helium", "why": "โค้ด: gemini-helium ก่อน → groq (deepseek ออก 20 ธ.ค.)"},'),
    ('    "research": {"skip": [], "model": "deepseek-flash", "why": "วิจัย: gemini → flash → groq"},',
     '    "research": {"skip": ["deepseek"], "model": "gemini-helium", "why": "วิจัย: gemini-helium → groq"},'),
    ('    "reason":   {"skip": ["groq"], "model": "deepseek-flash", "why": "งานคิด: deepseek 70% / ฟรี 30%"},',
     '    "reason":   {"skip": ["groq", "deepseek"], "model": "gemini-helium", "why": "งานคิด: gemini-helium (ฟรี)"},'),
])

# 5) team.sh — labels + drop deepseek WORKER/ADVISOR rows, add FRONTEND agy row
edit("bin/team.sh", [
    ('printf "%-9s %-12s %-30s " "CODER" "เขียนโค้ด" "Gemini 4 Hydrogen (REST)"; \\\n  [ -n "${GEMINI_API_KEY:-}" ] && echo "OK key=yes" || echo "NO KEY"',
     'printf "%-9s %-12s %-30s " "CODER" "เขียนโค้ด" "Gemini Helium (REST, ฟรี)"; \\\n  [ -n "${GEMINI_API_KEY:-}" ] && echo "OK key=yes" || echo "NO KEY"'),
    ('printf "%-9s %-12s %-30s " "WORKER" "งานเยอะ/ซ้ำ" "dsh headless (deepseek-flash)"; \\\n  dsh --version >/dev/null 2>&1 && [ -n "${DEEPSEEK_API_KEY:-}" ] && echo "OK $(dsh --version)" || echo "DOWN"',
     'printf "%-9s %-12s %-30s " "FRONTEND" "หน้าเว็บ/สคริปต์" "Antigravity CLI (agy) — บัญชี Google"; \\\n  [ -x /root/.local/bin/agy ] && /root/.local/bin/agy login --status 2>&1 | head -1 || echo "DOWN"'),
    ('printf "%-9s %-12s %-30s " "ADVISOR" "งานคิดยาก" "dsh --patch dsh-pro.yml (v4-pro)"; \\\n  [ -f /root/hermes_shared/dsh-pro.yml ] && echo "OK patch=yes" || echo "NO PATCH"\n', ''),
    ('printf "%-9s %-12s %-30s " "RESEARCHER" "สังเคราะห์รายงาน" "Gemini 4 Hydrogen (REST)"; \\',
     'printf "%-9s %-12s %-30s " "RESEARCHER" "สังเคราะห์รายงาน" "Gemini Helium (REST, ฟรี)"; \\'),
])

# 6) AGENT canon note
note = B / "growth/HELIUM_SWITCH_20261220.md"
note.write_text(
    "# สลับทีมโค้ด -> Gemini Helium + ถอด DeepSeek (Kamin 20 ธ.ค. 2026)\n\n"
    "- Gemini Helium (`gemini-helium`, ออก 18 ธ.ค. 2026) ใช้ได้กับ GEMINI_API_KEY free tier (ทดสอบ 200 OK: PONG) · $1.50/$7.50 ต่อ M (pay), ฟรีมีโควตา\n"
    "- `bin/gemini.py` default model = `gemini-helium`\n"
    "- `bin/route.sh`: kind code/impl/function/short/free/rename/format/summarize/classify/deep/design/review/arch/audit -> gemini (Helium) · FE fallback = groq · chain gemini = `gemini groq cf` · dsh/dsh-pro chain -> `gemini groq`\n"
    "- `bin/role_route.py`: coder/writer/research/reason -> skip deepseek, model gemini-helium\n"
    "- `bin/team.sh`: ตัด WORKER(dsh deepseek) + ADVISOR(dsh-pro) ออก · เพิ่ม FRONTEND = Antigravity CLI (agy)\n"
    "- `growth/quota/dead.txt`: ลบบรรทัด gemini ที่ค้างจาก 17 พ.ย. ( helium ใช้ได้) · deepseek ยัง PERMANENT\n",
    encoding="utf-8",
)
CHANGES.append("growth/HELIUM_SWITCH_20261220.md")
print("changed:", CHANGES)
