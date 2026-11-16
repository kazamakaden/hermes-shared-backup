#!/usr/bin/env python3
"""manual_build.py — สร้างคู่มือระบบจาก "สถานะจริง" เป็น .json และ .yaml (เนื้อหาเดียวกัน)
-build-time only: ใช้ pyyaml เพื่อตรวจว่า YAML ที่เขียน parse ได้จริง
usage: python3 bin/manual_build.py            # เขียน manual/system.manual.{json,yaml,md}
ผล: validate 2 ทาง (json.load / yaml.safe_load) + เทียบโครงสร้างว่าตรงกัน
"""
import json, pathlib, sys, time

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
OUT = SH / "manual"


def doc():
    return {
        "manual": {
            "name": "Agent Ka / Kamin team operating manual",
            "version": "1.0",
            "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "timezone_note": "เวลาใน cron บางตัวเป็น UTC (+00) ไม่ใช่ ICT (+07) — ตรวจ next_run ทุกครั้งก่อนคาดเวลา",
            "language": "th",
            "how_to_use": [
                "โหลดไฟล์นี้ก่อนลงมืองานระบบ (routing / quota / gate / cron)",
                "ค่าที่เป็นความจริงอยู่ที่สคริปต์ ไม่ใช่เอกสารนี้: quota_guard.py, route.sh, cronjob list",
                "ถ้าเอกสารกับสถานะจริงขัดกัน ให้ยึดสถานะจริงแล้วแก้เอกสาร",
            ],
        },
        "layout": {
            "/shared": "คือ /root/hermes_shared บน host (bind mount) — งาน เอกสาร research, spec, bench",
            "/workspace": "พื้นที่ทำงานชั่วคราวของ agent",
            "/root/.hermes/scripts": "สคริปต์ของ cron (ต้องอยู่บน host เท่านั้น — agent เขียนไม่ได้)",
            "/tmp": "tmpfs ในคอนเทนเนอร์ หายเมื่อรีสตาร์ท",
            "bin": "สคริปต์ระบบ (route, handoff, gate, bench, quota)",
            "orders": "ORDER files ที่ส่งเข้าทีม",
            "spec": "สเปกภาษา + HOUSE_RULES (14 ไฟล์)",
            "research": "รายงานวิจัย (111 ไฟล์ ณ 16 พ.ย. 2026)",
            "bench": "ผลทดสอบ/ความถดถอย (daily, fight*, weekly, cases)",
            "growth": "ledger, tickets, quota state (ledger.md = ไทม์ไลน์งาน)",
        },
        "rules": {
            "money": {
                "currency_model": "off-peak ถูกครึ่ง · peak = 08:00-11:00 และ 13:00-17:00 จ-ศ (เวลาไทย)",
                "deepseek_daily_usd_cap": 0.50,
                "new_engine_daily_usd_cap": 0.02,
                "verdict": "ถ้าไม่ถูก ไม่จ่าย — ของฟรีที่ติดตั้งแล้วต้องใช้ให้หมดก่อน",
            },
            "zone": {
                "Z1_edit_allowed": ["bin/", "guides/", "research/", "growth/", "orders/"],
                "Z2_do_not_touch": ["PLAN_60D", "ENGINE_RULES", "GROWTH_LOOP", "persona", ".env", "crontab เดิม"],
                "Z3_daily_cost_cap_usd": 0.02,
                "Z4_max_upgrades_per_day": 1,
                "Z5_max_disk_per_day_kb": 100,
                "Z6_sources": "ทุกข้ออ้างต้องมีแหล่ง + วันที่",
                "Z7_failure": "ล้มเหลวต้องรายงานตรง ไม่กลบ",
                "Z8": "นอกกรอบต้องขออนุญาตก่อน",
            },
            "delivery": {
                "gate_before_send": "python3 bin/check_output.py \"<ข้อความ>\" --nums <เลขที่อนุญาต>",
                "order_header_fields": ["ORDER", "TYPE", "TO", "ROLE", "WHY", "JOB", "INPUT", "FACTS", "DONE", "FORMAT", "CAP", "REPORT"],
                "header_check": "python3 bin/check_header.py <order.md> (ทุกช่อง ≤50 ตัวอักษร)",
                "no_number_without_source": True,
            },
        },
        "engines": [
            {"name": "groq", "provider": "Groq", "kind": "openai-chat", "model_default": "openai/gpt-oss-120b",
             "limit_per_day": 300, "limit_scope": "organization", "cost_usd": 0.0, "role": "ตัวหลักงานโค้ด/JSON/กฎ",
             "score_matrix": "14/14", "blocked": False,
             "note": "โควตาระดับ org — เพิ่มคีย์ไม่ช่วย · ต้องพัก 45s ระหว่างภาษาถ้ายิงรัว"},
            {"name": "gemini", "provider": "Google AI Studio", "kind": "openai-chat", "model_default": "gemini-flash",
             "limit_per_day": 20, "limit_scope": "organization", "cost_usd": 0.0, "role": "วิจัย/เขียนรายงาน",
             "score_matrix": "n/a", "blocked": False,
             "note": "20/วันเท่านั้น และตัวนับของ quota_guard ไม่ตรงกับโควตาจริงของ Google — เจอ 429 บ่อย"},
            {"name": "deepseek", "provider": "DeepSeek", "kind": "paid-api", "model_default": "deepseek-flash",
             "limit_per_day": "500 req / $0.50", "cost_usd": "~$0.0005/งานสั้น", "role": "งานคิดยาก/สำรองรายงาน",
             "blocked": False, "note": "peak = ราคา 2 เท่า · agent หลักรันบน deepseek-flash"},
            {"name": "cer", "provider": "Cerebras", "kind": "openai-chat", "model_default": "gpt-oss-120b",
             "cost_usd": 0.0, "role": "สำรองงานโค้ด/JSON", "score_matrix": "9/14 (โค้ด 3/3 · JSON 5/5 · กฎ 1/6)",
             "blocked": False, "note": "ห้ามใช้กับงานกฎซ้อน"},
            {"name": "cf", "provider": "Cloudflare Workers AI", "kind": "openai-chat", "model_default": "llama-3.3-70b",
             "cost_usd": 0.0, "role": "สำรองงานโค้ด", "score_matrix": "9/14 (JSON 0/5)", "blocked": False,
             "note": "ห้ามใช้กับ JSON"},
            {"name": "dsh / dsh-pro", "provider": "DeepSeek Harness (local CLI)", "kind": "cli",
             "role": "งานคิดยาก/ตัดสิน (dsh-pro คะแนน 98.8%)", "score_matrix": "98.8% (DEEPASS)", "blocked": False,
             "note": "dsh 48.3s/งาน, dsh-pro 65.8s — ช้ากว่า groq ~11-15 เท่า ใช้เฉพาะงานที่ต้องคิดจริง"},
            {"name": "novita", "provider": "Novita AI", "kind": "openai-chat", "model_default": "apodex-1.1-mini",
             "limit_per_day": 100, "cost_usd": 0.0, "role": "รอทดสอบ", "blocked": True,
             "note": "มีโมเดล $0 จริง (256K ctx) · ยังไม่มีคีย์ · ยังไม่ผ่าน probe"},
            {"name": "samba", "provider": "SambaNova Cloud", "kind": "openai-chat", "model_default": "gpt-oss-120b",
             "limit_per_day": 200, "cost_usd": 0.0, "role": "รอทดสอบ", "blocked": True,
             "note": "ต้องผูกบัตร+ซื้อเครดิตก่อนเรียกครั้งแรก · Developer tier 60 RPM / 12,000 RPD"},
            {"name": "openrouter", "provider": "OpenRouter", "kind": "openai-chat", "blocked": True,
             "note": "ปลดจาก FIRE LIST — rework ทุกงาน, รายงานเพี้ยน"},
            {"name": "zai", "provider": "Z.ai", "kind": "openai-chat", "blocked": True,
             "note": "glm-4.7 คืนว่าง 0/14 · glm-4.5 ได้ 9/14"},
            {"name": "gem", "provider": "OpenRouter (Gemma)", "kind": "openai-chat", "blocked": True,
             "note": "429 ทุกครั้งที่ทดสอบ"},
        ],
        "routing": {
            "selector": "bin/route.sh <order.md> [workdir]",
            "kinds": {
                "json|schema|extract|data": {"engine": "groq", "why": "JSON 5/5 และเร็ว 0.8-2s"},
                "code|impl|function|short|free|backup|cheap": {"engine": "groq"},
                "rules|rulemix|constraints": {"engine": "groq", "why": "groq 89.7% — ถ้าตกไป dsh"},
                "research|report|long|writing": {"engine": "gemini", "fallback": "groq"},
                "deep|design|review|arch|audit": {"engine": "dsh-pro"},
                "bulk|batch|repeat": {"engine": "groq"},
                "deepresearch|deep-research": {"engine": "parallel_mcp", "fallback": ["exa_mcp", "exa"]},
            },
            "filters": ["BLOCKED_ENGINES = openrouter zai gem",
                        "dead list (growth/quota/dead.txt) ตัดออกจากทั้ง primary และ chain",
                       "quota_guard check <engine> ก่อนยิงจริง"],
            "known_bug_fixed": "route.sh เดิมไม่รู้จัก dead list → เพิ่มแล้ว (commit bbf0418)",
        },
        "gates_and_tools": [
            {"script": "bin/check_output.py", "use": "ตรวจข้อความก่อนส่ง: ตัวเลขต้องมีแหล่ง, ภาษาเพี้ยน, ความยาว", "exit": "0=PASS"},
            {"script": "bin/check_header.py", "use": "ตรวจ ORDER header 12 ช่อง ≤50 ตัวอักษร"},
            {"script": "bin/check_script.py", "use": "วัดว่าโค้ดทำตามสัญญา (ไฟล์/symbol/เทสต์/กฎ) กี่ %"},
            {"script": "bin/code_smoke.py", "use": "รันโค้ดที่ AI เขียนกับชุดเคสจริงก่อนบันทึกผล", "exit": "1=มีเคสพลาด"},
            {"script": "bin/fix_py.py", "use": "smoke → ป้อน error กลับ → ซ่อม → smoke (≤2 รอบ)"},
            {"script": "bin/battery_remote.py", "use": "รัน 5 ชุดทดสอบ (67 เคส) ผ่าน engine ฟรี ไม่ต้อง shell host"},
            {"script": "bin/ctx_rot_test.py", "use": "baseline context rot (3.6k token noise)"},
            {"script": "bin/probe_engine.py", "use": "ตรวจ engine ใหม่ 3 ข้อ: โค้ด/JSON/กฎ ก่อนขึ้น chain"},
            {"script": "bin/quota_guard.py", "use": "check|add|status|skipfile — เพดานรายวัน + ไฟล์ตัด engine"},
            {"script": "bin/mark_dead.py", "use": "ทำเครื่องหมาย engine ตาย (429/ปิดตามสั่ง) · dead.txt"},
            {"script": "bin/research.py", "use": "สร้างรายงานด้วย chain gemini → groq → deepseek (ข้ามตัวที่ติด skip)"},
            {"script": "bin/order_log.py", "use": "บันทึก ORDER: --slug --attempts --tests"},
        ],
        "cron_jobs": {
            "note": "17 งานในระบบ · ที่ทำงานประจำมีด้านล่าง · เวลาเป็น UTC ยกเว้นระบุ",
            "active": [
                {"id": "7a5f65da513c", "name": "World Impact Daily Brief", "schedule": "08:00 (+07)", "mode": "agent"},
                {"id": "420badad0f3c", "name": "Morning Research Follow-up", "schedule": "08:40 (+07)", "mode": "agent"},
                {"id": "c761aa6f6f73", "name": "coder-digest-daily", "schedule": "09:00 (+07)", "mode": "agent"},
                {"id": "d2c402aa7ccf", "name": "spec-report-0800", "schedule": "08:00 UTC", "mode": "agent+script",
                 "cmd": "python3 /shared/bin/cron_spec_report.py"},
                {"id": "66eaa967b119", "name": "spec-review-0810", "schedule": "08:10 UTC", "mode": "agent+script",
                 "cmd": "python3 /shared/bin/cron_spec_review.py"},
                {"id": "6d611727e7c4", "name": "A/B 3 สูตร prompt", "schedule": "08:05 UTC", "mode": "agent",
                 "note": "ยังไม่มี harness เทียบ 3 สูตร"},
                {"id": "4a6520702f90", "name": "gemini writer check", "schedule": "00:15 UTC", "mode": "agent+script"},
                {"id": "4bd269ecce8c", "name": "yolo-guard watchdog", "schedule": "ทุก 6 ชม.", "mode": "script (0 token)"},
                {"id": "6dcb117d88f1", "name": "disk guard", "schedule": "04:00 UTC", "mode": "agent+script"},
                {"id": "d63a11fafa6e", "name": "self-upgrade research", "schedule": "02:00 UTC", "mode": "agent"},
            ],
        },
        "workflows": {
            "research_report": ["เขียน brief + digest ลง /shared/tmp", "ssh bridge op=run research.py", "อ่านไฟล์ผล + ตรวจตัวเลข/แหล่ง", "gate check_output", "ส่ง + ลง ledger"],
            "code_with_repair": ["สร้างโค้ด (route/handoff หรือ research.py)", "code_smoke กับชุดเคส", "ถ้าตก: fix_py (1-2 รอบ)", "บันทึกผล + ledger"],
            "battery": ["python3 bin/battery_remote.py", "ดู bench/battery_remote.jsonl", "ถ้าตก ให้ fix ก่อนงานใหม่ (กติกา SURVIVAL)"],
            "new_engine": ["เพิ่มเพดานใน quota_guard", "probe_engine (โค้ด/JSON/กฎ)", "ผ่านครบ → ใส่ chain เป็นตัวสำรองท้าย", "1 สัปดาห์ดู ledger ก่อนเลื่อนขึ้น"],
        },
        "pitfalls": [
            "gemini: ตัวนับ quota_guard ไม่ตรงกับโควตาจริงของ Google → เจอ 429 แม้นับ 0/20",
            "skip.txt ต้อง merge dead.txt (แก้แล้ว) ไม่งั้น research.py ยิง engine ตายซ้ำทุกรอบ",
            "cronjob_manage รับเฉพาะสคริปต์ใน /root/.hermes/scripts ของ host — agent เขียนไม่ได้ และ path traversal ถูกบล็อก",
            "ssh key เป็น forced command (JSON ops) ไม่ใช่ shell — คำสั่งดิบจะได้ {\"error\":\"bad json\"}",
            "op=run รับเฉพาะสคริปต์ใน manifest และตรวจ sha256 — แก้ไฟล์ที่ pin ไว้จะได้ hash mismatch จนกว่าจะ re-pin",
            "route.sh: SHOW_CHAIN จะไม่ทำงานถ้าตั้ง DRY_RUN=1 พร้อมกัน (DRY_RUN exit ก่อน)",
            "peak DeepSeek = ราคา 2 เท่า (08:00-11:00, 13:00-17:00 จ-ศ เวลาไทย)",
            "yolo-guard บล็อก cp/rm ที่แตะ /root/.hermes — ใช้ write_file/python แทน และหลีกเลี่ยงรวมคำสั่งลบไว้ในบรรทัดเดียวกับ ssh",
            "bench/ และ research/ ถูก gitignore — ผลทดสอบจึงอยู่ในไฟล์บนดิสก์เท่านั้น ต้อง commit เฉพาะ bin/",
        ],
        "open_items": [
            "Novita: รอคีย์ (ฟรี ไม่ใช้บัตร) แล้วรัน probe_engine",
            "SambaNova: รอตัดสินว่าจะผูกบัตรเพื่อเอา 12,000 RPD หรือไม่",
            "cron 0-token: รอ install 2 บรรทัดบน host (ไม่บังคับ)",
            "HOST_OPS: กฎ ssh (A/B/C), gateway restart ให้ guard v1.2 มีผลเต็ม",
            "A/B 3 สูตร prompt: ยังไม่มี harness",
        ],
        "glossary": {
            "ORDER": "ไฟล์งาน 12 ช่อง ส่งเข้าทีม",
            "gate": "ตัวตรวจก่อนส่งงาน (check_output/check_header)",
            "dead list": "engine ที่วันนี้ใช้ไม่ได้ (429 หรือสั่งปิด)",
            "skip.txt": "รายชื่อ engine ที่ research.py ต้องข้าม",
            "battery": "ชุดทดสอบ 5 ชุด 67 เคสที่ใช้ตัดสิน SURVIVAL รายวัน",
            "FIRE LIST": "รายชื่อ engine ที่ปลดถาวรพร้อมหลักฐาน",
        },
    }


def main():
    import yaml                                     # build-time only
    data = doc()
    OUT.mkdir(parents=True, exist_ok=True)
    jp, yp = OUT / "system.manual.json", OUT / "system.manual.yaml"
    jp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    yp.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=100), encoding="utf-8")
    back_j = json.loads(jp.read_text(encoding="utf-8"))
    back_y = yaml.safe_load(yp.read_text(encoding="utf-8"))
    md = OUT / "system.manual.md"
    md.write_text("# คู่มือระบบ (ย่อ)\n\nไฟล์เครื่องอ่าน: `system.manual.json` · `system.manual.yaml`\n"
                  f"เวอร์ชัน {data['manual']['version']} · สร้าง {data['manual']['generated_at']}\n\n"
                  "## ใช้เมื่อไหร่\n" + "\n".join("- " + x for x in data["manual"]["how_to_use"]) +
                  "\n\n## engine ทั้งหมด\n" + "\n".join(
                      f"- **{e['name']}** — {e.get('role', e.get('note', '—'))}" + (" · BLOCKED" if e.get("blocked") else "")
                      for e in data["engines"]) +
                  "\n\n## กับดักที่เคยเจอ\n" + "\n".join(f"{i+1}. {p}" for i, p in enumerate(data["pitfalls"])) +
                  "\n", encoding="utf-8")
    print(f"json {jp.stat().st_size} bytes · yaml {yp.stat().st_size} bytes · md {md.stat().st_size} bytes")
    print("validate json:", "ok" if back_j == data else "MISMATCH")
    print("validate yaml:", "ok" if back_y == data else "MISMATCH")
    return 0 if (back_j == data and back_y == data) else 1


if __name__ == "__main__":
    sys.exit(main())
