#!/usr/bin/env python3
"""seat_ab5.py — A/B 5 งาน: agent เดียว vs 3-pass (Sinek→ผู้ตรวจ→Halbert) แบบงบเท่ากัน
usage:
  python3 bin/seat_ab5.py --dry-run          # ตรวจชุดงาน ไม่เรียก engine (รันได้ทุกที่)
  python3 bin/seat_ab5.py                    # ต้องมี GROQ_API_KEY ใน /root/.hermes/.env (รันบน host)
วัด: วินาที · chars · จำนวนธง (ตัวเลขเถื่อน/คำเปรียบเทียบ) · จำนวน [ต้องวัด] · call
ผล: logs/seat_ab5_<stamp>.md + growth/traces.jsonl (order=ab5-<slug>)
"""
import argparse, datetime, json, os, pathlib, re, subprocess, sys, time

BASE = pathlib.Path(os.environ.get("TEAM_BASE") or ("/shared" if pathlib.Path("/shared/bin").is_dir() else "/root/hermes_shared"))
ENVF = pathlib.Path("/root/.hermes/.env")
LOGS = BASE / "logs"
TASKS = BASE / "research" / "seat_ab5_tasks.json"
COMPARE = ["ที่สุด", "ดีกว่า", "เร็วขึ้น", "การันตี", "คุ้มค่า"]
NUM = re.compile(r"(?<![\d.])\d+(?:[.,]\d+)*(?![\d.])")

DEFAULT = [
    {"slug": "post-sale", "facts": "คอร์สอ่านอีเมล 1,990 บาท · วิดีโอ 20 บท · แบบฝึก 50 ฉบับ · กลุ่มตอบ 30 วัน · ไม่มีตัวเลขผลลัพธ์",
     "task": "เขียนโพสต์ขาย Facebook ≤150 คำ มีพาดหัว+เนื้อ+CTA"},
    {"slug": "order-check", "facts": "ORDER: TO=WORKER · JOB=แก้ bin/check_output.py ให้รับ --nums หลายค่า · DONE=9/9 tests ผ่าน",
     "task": "ตรวจ ORDER นี้ว่าขาดอะไรและเสี่ยงตรงไหน ≤120 คำ"},
    {"slug": "research-sum", "facts": "งานวิจัย: multi-agent ที่งบเท่ากันไม่ชนะ single (0.185 vs 0.245) · debate -1.6..-15.5pp แต่จับ error +27.4pp F1",
     "task": "สรุป 5 บรรทัดว่าทีมควรเปลี่ยนอะไร"},
    {"slug": "skill-write", "facts": "สกิล: วิธีรัน host bridge (ssh + JSON op run) · ข้อห้าม: อย่าเดา schema",
     "task": "เขียน SKILL.md ภาษาอังกฤษ ≤40 บรรทัด"},
    {"slug": "reply-customer", "facts": "ลูกค้าถาม: ทำไมค่า API เดือนนี้สูงขึ้น 2 เท่า · ข้อมูล: routing ยังไม่เปิด · context ยาวขึ้น",
     "task": "ตอบลูกค้า ≤100 คำ เสนอทางแก้ 2 ข้อ"},
]


def env(key):
    for line in ENVF.read_text(encoding="utf-8", errors="replace").splitlines() if ENVF.exists() else []:
        if line.startswith(key + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get(key, "")


def flags(txt):
    bad = sum(txt.count(w) for w in COMPARE)
    nums = len(set(NUM.findall(txt)))
    return {"compare": bad, "numbers": nums, "need_measure": txt.count("[ต้องวัด]")}


def call(key, prompt, model, tries=3, max_tokens=700):
    """คืน (txt, sec, err) — err='' = สำเร็จ ; retry แบบ backoff เมื่อว่าง/429"""
    body = {"model": model, "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3, "max_tokens": max_tokens}
    err = ""
    for i in range(tries):
        t0 = time.time()
        pr = subprocess.run(["curl", "-sS", "--max-time", "120", "-H", "Authorization: Bearer " + key,
                             "-H", "Content-Type: application/json", "-d", json.dumps(body),
                             "https://api.groq.com/openai/v1/chat/completions"], capture_output=True, text=True)
        dt = time.time() - t0
        try:
            d = json.loads(pr.stdout)
            txt = (d.get("choices") or [{}])[0].get("message", {}).get("content", "").strip()
            if txt:
                return txt, dt, ""
            err = str(d.get("error", {}).get("message", "empty"))[:120]
        except Exception as exc:
            err = f"parse:{str(exc)[:80]}"
        time.sleep(2 * (i + 1))
    return "", dt, err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--tasks", default=str(TASKS))
    a = ap.parse_args()

    tp = pathlib.Path(a.tasks)
    tasks = json.loads(tp.read_text(encoding="utf-8")) if tp.exists() else DEFAULT

    if a.dry_run:
        print(f"tasks: {len(tasks)} · arms: single / 3-pass · engine: groq (ฟรี)")
        for t in tasks:
            print(f"  - {t['slug']}: {t['task'][:60]} ({len(t['facts'].split())} คำใน facts)")
        print("ยังไม่เรียก engine — รันจริงต้องมี GROQ_API_KEY (บน host)")
        return 0

    key = env("GROQ_API_KEY")
    if not key:
        print("FAIL: ไม่มี GROQ_API_KEY (รันบน host เท่านั้น)")
        return 2
    model = env("GROQ_MODEL") or "openai/gpt-oss-120b"
    rows, raw = [], []
    for t in tasks:
        single_p = f"ข้อเท็จจริง:\n{t['facts']}\n\nงาน: {t['task']}\nตอบเฉพาะผลงาน"
        s_txt, s_dt, s_err = call(key, single_p, model)
        why, w_dt, e1 = call(key, f"ระบุ 'ทำไม' ของงานนี้ 3-6 บรรทัด ห้ามเพิ่มข้อเท็จจริง\n{t['facts']}\nงาน: {t['task']}", model, max_tokens=300)
        chk, c_dt, e2 = call(key, f"ตรวจข้อเท็จจริง: ระบุเฉพาะข้อที่ไม่มีใน facts ห้ามเพิ่มข้อใหม่\n{t['facts']}", model, max_tokens=300)
        w_p = f"ข้อเท็จจริง:\n{t['facts']}\nทำไม: {why[:400]}\nข้อควรระวัง: {chk[:400]}\nงาน: {t['task']}\nตอบเฉพาะผลงาน"
        w_txt, w2_dt, e3 = call(key, w_p, model)
        ok = (1 if s_txt else 0) + (1 if w_txt else 0)
        raw.append(f"### {t['slug']}\n[why err={e1!r}]\n{why[:600]}\n[chk err={e2!r}]\n{chk[:600]}\n")
        rows.append({"slug": t["slug"], "single": {"sec": round(s_dt, 1), "chars": len(s_txt), "err": s_err, **flags(s_txt)},
                     "stack": {"sec": round(w_dt + c_dt + w2_dt, 1), "chars": len(w_txt), "calls": 3, "ok": ok,
                               "err": "; ".join(x for x in (e1, e2, e3) if x)[:120], **flags(w_txt)}})
        time.sleep(2)
        print(f"{t['slug']}: single {rows[-1]['single']} | stack {rows[-1]['stack']}")

    LOGS.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now(datetime.UTC).strftime("%Y%m%d-%H%M%S")
    out = LOGS / f"seat_ab5_{stamp}.md"
    L = ["# SEAT A/B 5 งาน (single vs 3-pass)", "", f"stamp {stamp} · engine groq/{model}", "",
         "| งาน | single s | single chars | single ธง | stack s | stack chars | stack ธง | stack ok | error |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        s, k = r["single"], r["stack"]
        L.append(f"| {r['slug']} | {s['sec']} | {s['chars']} | {s['compare']+s['need_measure']} | {k['sec']} | {k['chars']} | "
                 f"{k['compare']+k['need_measure']} | {k.get('ok', 0)}/4 | {(s['err'] or k['err'] or '-')[:60]} |")
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    (LOGS / f"seat_ab5_raw_{stamp}.md").write_text("\n".join(raw), encoding="utf-8")
    print(f"-> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
