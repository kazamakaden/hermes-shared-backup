#!/usr/bin/env python3
"""team_chart.py — สร้าง TEAM_INFO.md + team.html จากข้อมูลชุดเดียว (กันข้อมูลไม่ตรงกัน)
จากนั้นใช้ browser screenshot เป็น PNG ได้ (หรือเปิดไฟล์ตรง ๆ)
usage: python3 bin/team_chart.py [--out-dir out]
"""
import argparse, datetime, html, pathlib, sys

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")

# ที่นั่ง / บทบาท / engine ปัจจุบัน / สถานะ / ชั้นงาน
SEATS = [
    ("01", "PLANNER (Agent Ka)", "สั่งงาน · ตรวจงาน · รายงาน · ตัดสินใจ", "deepseek-flash + tools", "active", "วางแผน"),
    ("02", "CODER", "เขียนโค้ด · แก้บั๊ก · เขียนเทสต์", "groq → deepseek-flash", "active", "งานหนัก"),
    ("03", "WORKER", "งานเยอะ/ซ้ำ/batch", "groq (bulk)", "active", "งานเบา"),
    ("04", "ADVISOR", "คิดยาก · รีวิวลึก · งานทั้งโปรเจกต์", "deepseek-v4-pro", "active", "งานใหญ่"),
    ("05", "GROQ", "เร็วสุด · สำรองตัวแรก", "groq/gpt-oss-120b", "active", "งานเบา"),
    ("06", "OPENROUTER", "—", "RETIRED", "retired", "—"),
    ("07", "IMAGE", "สร้างรูปฟรี", "pollinations / cf-flux", "active", "งานเบา"),
    ("08", "GOOGLE", "Gmail · Calendar · Drive", "gws OAuth", "active", "เครื่องมือ"),
    ("09", "BRAVE", "ค้นเว็บให้ทีมวิจัย", "Brave Search API", "active", "เครื่องมือ"),
    ("10", "SANDBOX", "รัน/ทดสอบใน container", "Docker", "active", "เครื่องมือ"),
    ("11", "RESEARCHER", "เขียนรายงานไทย + อ้างอิง", "gemini → groq → deepseek", "active", "งานวิจัย"),
    ("12", "DEEP-RESEARCH", "ทีม 3 บท: ค้น(MCP) → เขียน → ตรวจ", "exa MCP 0.5s / parallel 1.3s → deepseek", "active", "งานวิจัย"),
    ("14", "WRITER", "พาดหัว · ข้อเสนอ · ข้อความขาย", "groq → gemini", "active", "งานเบา"),
]

TIERS = [
    ("ฟรี 40%", "งานเบา: สรุป · จัดรูปแบบ · เปลี่ยนชื่อ · แปล", "groq 2s · gemini (โควตารีเซ็ตเที่ยงคืน)", "#22c55e"),
    ("จ่าย 60%", "งานหนัก: โค้ด · ตัวเลข · JSON · วิเคราะห์", "deepseek-flash · ~$0.0006/งาน", "#38bdf8"),
    ("PRO", "งานใหญ่: ทั้งโปรเจกต์ · รวมงาน 2 ทีม", "deepseek-v4-pro · ~$0.003/งาน", "#a78bfa"),
]

GATES = ["pick_mode", "preflight", "tier_route", "critic_run", "gate_text", "sanitize", "deliver.sh"]


def counts():
    active = sum(1 for s in SEATS if s[4] == "active")
    retired = sum(1 for s in SEATS if s[4] == "retired")
    blocked = sum(1 for s in SEATS if s[4] == "blocked")
    extra = sum(1 for s in SEATS if s[4] == "extra")
    return active, retired, blocked, extra


def write_md(path):
    active, retired, blocked, extra = counts()
    L = []
    L.append("# TEAM INFO — ทีม Agent Ka (ข้อมูลจริง 15 พ.ย. 2026)\n")
    L.append(f"- **ที่นั่งทีมทั้งหมด:** {len(SEATS) - extra} (ใช้งาน **{active}** · ปลด **{retired}** · ปิด **{blocked}**)")
    L.append(f"- **บทเพิ่มที่ไม่นับเป็นที่นั่ง:** {extra}" + (" (PERSONAL ถูกปลด 15 พ.ย. 2026 ตามคำสั่ง Kamin)" if extra == 0 else " (PERSONAL — เขียนเรื่องสุนัข)"))
    nc = len(list((SH / "agents").glob("*.md")))
    L.append(f"- **การ์ดรายบุคคล:** {nc} ไฟล์ใน `agents/` (รวม engine cards E_CER/E_CF/E_ZAI และ H01/H02)")
    L.append("- **ทีมย่อย:** TEAM CODING + TEAM RESEARCH · PLANNER ใช้ร่วมกัน")
    L.append("")
    L.append("## ตารางที่นั่ง → หน้าที่ → engine ปัจจุบัน\n")
    L.append("| # | ที่นั่ง | หน้าที่ | Engine | ชั้นงาน | สถานะ |")
    L.append("|---|---|---|---|---|---|")
    for n, seat, role, eng, st, tier in SEATS:
        L.append(f"| {n} | {seat} | {role} | {eng} | {tier} | {st} |")
    L.append("")
    L.append("## การแบ่งชั้นงาน 60/40 (Kamin 15 พ.ย.)\n")
    L.append("| ชั้น | งาน | engine |")
    L.append("|---|---|---|")
    for t, w, e, _ in TIERS:
        L.append(f"| {t} | {w} | {e} |")
    L.append("")
    L.append("## ประตูก่อนส่งงาน (7 ชั้น)\n")
    L.append(" → ".join(f"`{g}`" for g in GATES))
    L.append("")
    L.append(f"_สร้างอัตโนมัติโดย `bin/team_chart.py` · {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}_")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    return path


def write_html(path):
    active, retired, blocked, extra = counts()
    cards = []
    for n, seat, role, eng, st, tier in SEATS:
        color = {"active": "#22c55e", "retired": "#ef4444", "blocked": "#f59e0b", "extra": "#64748b"}[st]
        hl = " highlight" if seat == "DEEP-RESEARCH" else ""
        badge = '<span class="badge">วิจัยเชิงลึก</span>' if seat == "DEEP-RESEARCH" else ""
        cards.append(f"""
      <div class="card {st}{hl}">
        <div class="row"><span class="num">{n}</span><span class="dot" style="background:{color}"></span>
          <span class="seat">{html.escape(seat)}</span>{badge}</div>
        <div class="role">{html.escape(role)}</div>
        <div class="eng">{html.escape(eng)}</div>
        <div class="tier">{html.escape(tier)} · <b>{st.upper()}</b></div>
      </div>""")

    tier_cards = "".join(
        f"""<div class="tcard" style="border-color:{c}">
              <div class="tname" style="color:{c}">{html.escape(t)}</div>
              <div class="twork">{html.escape(w)}</div>
              <div class="teng">{html.escape(e)}</div>
            </div>""" for t, w, e, c in TIERS)

    doc = f"""<!doctype html><html lang="th"><head><meta charset="utf-8">
<title>TEAM INFO — Agent Ka</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@400;600;800&display=swap');
  * {{ box-sizing: border-box; }}
  body {{ margin:0; padding:34px 38px; background:#0b1120; color:#e2e8f0;
         font-family:'Noto Sans Thai',system-ui,sans-serif; width:1280px; }}
  h1 {{ font-size:34px; margin:0 0 4px; letter-spacing:-.5px; }}
  .sub {{ color:#94a3b8; font-size:15px; margin-bottom:20px; }}
  .kpis {{ display:flex; gap:12px; margin-bottom:22px; }}
  .kpi {{ background:#111c33; border:1px solid #1e293b; border-radius:14px; padding:12px 18px; flex:1; }}
  .kpi b {{ display:block; font-size:26px; line-height:1.1; }}
  .kpi span {{ color:#94a3b8; font-size:13px; }}
  .grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-bottom:22px; }}
  .card {{ background:#111c33; border:1px solid #1e293b; border-radius:14px; padding:12px 14px; }}
  .card.retired {{ opacity:.55; border-style:dashed; }}
  .card.blocked {{ opacity:.7; }}
  .card.extra {{ opacity:.65; }}
  .card.highlight {{ border:2px solid #22d3ee; box-shadow:0 0 0 3px rgba(34,211,238,.12); }}
  .badge {{ margin-left:auto; font-size:10px; background:#22d3ee; color:#04222a; font-weight:800;
            padding:2px 7px; border-radius:99px; }}
  .row {{ display:flex; align-items:center; gap:8px; margin-bottom:6px; }}
  .num {{ font-size:12px; color:#64748b; font-variant-numeric:tabular-nums; }}
  .dot {{ width:8px; height:8px; border-radius:99px; }}
  .seat {{ font-weight:800; font-size:16px; }}
  .role {{ color:#cbd5e1; font-size:12.5px; min-height:32px; }}
  .eng {{ color:#7dd3fc; font-size:12px; font-family:ui-monospace,monospace; margin-top:4px; }}
  .tier {{ color:#64748b; font-size:11px; margin-top:6px; }}
  h2 {{ font-size:17px; margin:0 0 10px; color:#e2e8f0; }}
  .tiers {{ display:grid; grid-template-columns:repeat(3,1fr); gap:12px; }}
  .tcard {{ background:#0f1a2e; border:2px solid; border-radius:14px; padding:12px 14px; }}
  .tname {{ font-weight:800; font-size:16px; margin-bottom:4px; }}
  .twork {{ font-size:12.5px; color:#cbd5e1; }}
  .teng {{ font-size:11.5px; color:#94a3b8; font-family:ui-monospace,monospace; margin-top:6px; }}
  .subs {{ display:grid; grid-template-columns:repeat(4,1fr); gap:10px; margin-top:20px; }}
  .sub {{ background:#0f1a2e; border:1px solid #22314d; border-radius:12px; padding:10px 12px; }}
  .sub b {{ font-size:13.5px; color:#e2e8f0; }}
  .sub span {{ display:block; font-size:11.5px; color:#94a3b8; margin-top:3px; }}
  .sub .m {{ font-family:ui-monospace,monospace; color:#7dd3fc; }}
  .gates {{ margin-top:20px; color:#94a3b8; font-size:13px; }}
  .gates code {{ background:#111c33; border:1px solid #1e293b; border-radius:6px; padding:2px 7px; color:#7dd3fc; }}
</style></head><body>
  <h1>ทีม Agent Ka — {len(SEATS) - extra} ที่นั่ง</h1>
  <div class="sub">สถานะจริง 15 พ.ย. 2026 · สร้างจาก bin/team_chart.py · ข้อมูลชุดเดียวกับ TEAM_INFO.md</div>
  <div class="kpis">
    <div class="kpi"><b>{active}</b><span>ใช้งานอยู่</span></div>
    <div class="kpi"><b>{retired}</b><span>ปลดแล้ว</span></div>
    <div class="kpi"><b>{blocked}</b><span>ปิดชั่วคราว</span></div>
    <div class="kpi"><b>{extra}</b><span>บทไม่นับทีม</span></div>
    <div class="kpi"><b>{len(list((SH / "agents").glob("*.md")))}</b><span>การ์ดใน agents/</span></div>
  </div>
  <div class="grid">{''.join(cards)}</div>
  <h2>การแบ่งชั้นงาน (60% จ่าย / 40% ฟรี)</h2>
  <div class="tiers">{tier_cards}</div>
  <h2 style="margin-top:20px">ทีมย่อยของ DEEP-RESEARCH (4 บท ทำงานต่อกัน)</h2>
  <div class="subs">
    <div class="sub"><b>SEARCHER · exa MCP</b><span class="m">web_search_exa</span><span>0.43–0.76s · 8 แหล่ง · ฟรี</span></div>
    <div class="sub"><b>SEARCHER · parallel MCP</b><span class="m">web_search</span><span>0.77–0.89s · 10 แหล่ง · ฟรี</span></div>
    <div class="sub"><b>WRITER · deepseek</b><span class="m">flash / v4-pro</span><span>28–51s · ~$0.001–0.003/งาน</span></div>
    <div class="sub"><b>CRITIC · โค้ด</b><span class="m">gate_text→fix_numbers→critic</span><span>0 token · จับเลขเฟื่อน/อักขระเพี้ยน</span></div>
  </div>
  <div class="gates">ประตูก่อนส่งงาน 7 ชั้น: {' '.join(f'<code>{g}</code>' for g in GATES)}</div>
</body></html>"""
    path.write_text(doc, encoding="utf-8")
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out")
    a = ap.parse_args()
    d = SH / a.out_dir
    d.mkdir(parents=True, exist_ok=True)
    md = write_md(SH / "TEAM_INFO.md")
    hp = write_html(d / "team.html")
    print(f"MD: {md}")
    print(f"HTML: {hp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
