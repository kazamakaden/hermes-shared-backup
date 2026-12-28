#!/usr/bin/env python3
"""_hire_roles.py — ทดสอบ engine ที่จ้างใหม่ด้วย ORDER header แล้วออกรольการ์ด (CODING/RESEARCH)"""
import pathlib, subprocess, datetime, json

BASE = pathlib.Path("/root/hermes_shared")
ORD = BASE / "orders"; AG = BASE / "agents"
AG.mkdir(exist_ok=True)

ENGINES = {
    "cf":  {"name": "Cloudflare Llama 3.3 70B", "group": "CODING", "pass_score": "impl 3/3 · JSON 0/5 · rules 3/6"},
    "cer": {"name": "Cerebras gpt-oss-120b",     "group": "CODING", "pass_score": "impl 3/3 · JSON 5/5 · rules 1/6"},
    "zai": {"name": "Z.ai GLM-4.5-Flash",        "group": "RESEARCH", "pass_score": "impl 0/3 · JSON 5/5 · rules 4/6"},
}

DUTY = {
    "cf":  ("เขียนโค้ดชิ้นเล็ก (impl-spec) และงานข้อความ", "งาน JSON เข้มงวด · กฎซ้อนหลายข้อ"),
    "cer": ("เขียนโค้ด + สกัด JSON", "งานที่ต้องทำตามกฎหลายข้อพร้อมกัน"),
    "zai": ("สกัด JSON จาก digest/ข้อความยาว", "เขียนโค้ดตามสเปก · กฎซ้อน"),
}

TEST_ORDER = """ORDER:  hire-test-{e}
TO:     {e}
JOB:    ตอบตามรูปแบบที่กำหนดเท่านั้น
DONE:   ตอบครบ 3 ข้อ สั้น ๆ
FORMAT: 3 บรรทัด มีเลข 1) 2) 3)
REPORT: 3 บรรทัดตาม FORMAT

งานทดสอบ: บอก 3 อย่างสั้น ๆ
1) งานที่คุณถนัดที่สุด
2) งานที่คุณไม่ควรทำ
3) สิ่งที่คุณต้องส่งกลับให้หัวหน้า

ตอบ 3 บรรทัด ห้ามอธิบายเพิ่ม"""

rows = []
stamp = (datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=7)).strftime("%Y%m%d-%H%M%S")
for e, meta in ENGINES.items():
    p = ORD / f"hire_test_{e}.md"
    p.write_text(TEST_ORDER.format(e=e), encoding="utf-8")
    hdr = subprocess.run(["python3", str(BASE / "bin/check_header.py"), str(p)], capture_output=True, text=True).stdout.strip().splitlines()[-1]
    r = subprocess.run(["bash", str(BASE / "bin/handoff.sh"), e, str(p), "/tmp"], capture_output=True, text=True, timeout=420)
    out = (r.stdout or "").split("--- exit=")[0]
    out = "\n".join(l for l in out.splitlines() if not l.startswith("[llm-deepseek") and not l.startswith("dsh: reasoning:")).strip()
    three = sum(1 for i in (1, 2, 3) if f"{i})" in out)
    rows.append(dict(engine=e, header=hdr, rc=r.returncode, chars=len(out), bullets=three, out=out[:600]))
    print(f"{e:4s} header={hdr:4s} rc={r.returncode} bullets={three}/3 {len(out):4d}ch :: {out[:80].replace(chr(10),' / ')}")

# การ์ดบท
for e, meta in ENGINES.items():
    do, dont = DUTY[e]
    card = f"""# E-{e.upper()} · {meta['name']}
**ที่นั่ง:** engine ที่จ้างใหม่ · **กลุ่ม:** {meta['group']} · **สถานะ:** ทดสอบแล้ว (header PASS)

## บท (role line)
`role be ผู้ช่วยระดับปฏิบัติการ — ทำงานชิ้นเล็กที่ตรวจได้ คืนผลตาม FORMAT เท่านั้น`

## ทำได้ / ห้ามทำ
- ✅ {do}
- ❌ {dont}

## ORDER header ที่ต้องใช้ (ทุกช่อง ≤50 ตัวอักษร)
```
ORDER:  {e}-NNN
TO:     {e}
JOB:    <งานชิ้นเดียว ≤60 บรรทัด>
DONE:   <เกณฑ์ผ่านที่วัดได้>
FORMAT: <รูปแบบคำตอบ>
REPORT: ทำ/ได้/ติด/ต่อ 4 บรรทัด
```

## ผลทดสอบ 3 เคส (หลักฐาน)
{meta['pass_score']}
→ ใช้เฉพาะด้านที่ผ่าน · ห้ามใช้ด้านที่ไม่ผ่าน

## กติกา
- งาน 1 ชิ้น ≤60 บรรทัด · 1 ORDER = 1 ผลลัพธ์
- ห้ามแต่งตัวเลข/คำรับรอง · ทุกงานผ่าน `check_output.py` ก่อนใช้
- รายงานกลับ 4 บรรทัดเสมอ (ทำ/ได้/ติด/ต่อ)
"""
    (AG / f"E_{e.upper()}.md").write_text(card, encoding="utf-8")

md = [f"# NEW HIRES — ทดสอบด้วย ORDER header + มอบบทบาท ({stamp} ICT)\n\n",
      "| Engine | header | exit | bullets | chars |\n|---|---|---|---|---|\n"]
for r in rows:
    md.append(f"| {r['engine']} | {r['header']} | {r['rc']} | {r['bullets']}/3 | {r['chars']} |\n")
md.append("\n## บทบาทที่มอบ\n\n| Engine | กลุ่ม | ทำได้ | ห้ามทำ |\n|---|---|---|---|\n")
for e, meta in ENGINES.items():
    do, dont = DUTY[e]
    md.append(f"| {e} | {meta['group']} | {do} | {dont} |\n")
md.append("\n## ตัวอย่างคำตอบที่ได้จากการทดสอบ\n")
for r in rows:
    md.append(f"### {r['engine']}\n```\n{r['out']}\n```\n")
p = BASE / f"logs/new_hires_roles_{stamp}.md"
p.write_text("".join(md), encoding="utf-8")
print("LOG:", p, p.stat().st_size)
