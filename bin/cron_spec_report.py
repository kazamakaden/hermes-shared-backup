#!/usr/bin/env python3
"""cron_spec_report.py — รายงานสุขภาพไฟล์ spec/ (ไม่ใช้ LLM · 0 token)
แทน cron 08:00 เดิม · รันได้ทั้งบน host และในคอนเทนเนอร์ (/shared)
usage: python3 bin/cron_spec_report.py
"""
import pathlib, sys, time

SH = pathlib.Path("/shared") if pathlib.Path("/shared").is_dir() else pathlib.Path("/root/hermes_shared")
SPEC = SH / "spec"


def main():
    if not SPEC.is_dir():
        print(f"spec report: ไม่พบโฟลเดอร์ {SPEC}")
        return 1
    files = sorted(SPEC.glob("*.md"))
    if not files:
        print(f"spec report: {SPEC} ว่าง")
        return 1
    stacks, rules, thin = [], [], []
    for f in files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        heads = sum(1 for ln in txt.splitlines() if ln.startswith("## "))
        kb = len(txt.encode()) / 1024
        name = f.stem
        if name == "HOUSE_RULES":
            rules.append((name, heads, kb))
        elif name == "COMPACT_RULES":
            continue
        else:
            stacks.append((name, heads, kb))
            if heads < 7:
                thin.append(f"{name} ({heads}/7)")
    print(f"spec report · {time.strftime('%Y-%m-%d %H:%M')} · {len(stacks)} stack + {len(rules)} house rules")
    print(f"หัวข้อ: " + " · ".join(f"{n.replace('_STACK','')} {h}/7" for n, h, _ in stacks))
    print(f"ขาดหัวข้อ: {', '.join(thin) if thin else 'ไม่มี — ครบทุกไฟล์'}")
    if rules:
        n, h, kb = rules[0]
        print(f"HOUSE_RULES: {h} หัวข้อ · {kb:.1f} KB")
    total = sum(kb for _, _, kb in stacks + rules)
    newest = max(files, key=lambda p: p.stat().st_mtime)
    age_h = (time.time() - newest.stat().st_mtime) / 3600
    print(f"รวม {total:.1f} KB · ไฟล์ล่าสุด {newest.name} ({age_h:.1f} ชม.ก่อน)")
    print(f"gate: python3 {SH}/bin/check_output.py --file {SPEC}/HOUSE_RULES.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
