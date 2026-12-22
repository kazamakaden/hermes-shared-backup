#!/usr/bin/env python3
"""pdf_factory.py — Thai HTML→PDF ผ่าน Chrome headless (Sarabun)
usage: pdf_factory.py TYPE "หัวเรื่อง" "บรรทัด 1" "บรรทัด 2" ...
       TYPE = memo | compare | expense | brief ; บรรทัดขึ้นต้น '- ' = bullet
ออก: /root/sync/document/PDF/<วันที่>_<slug>.pdf"""
import os, pathlib, re, subprocess, sys, time, unicodedata

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
OUT = pathlib.Path("/root/sync/document/PDF")
TPL = {"memo": "บันทึกข้อความ", "compare": "ตารางเปรียบเทียบ", "expense": "สรุปรายจ่าย", "brief": "โน้ตย่อ"}
FOREIGN = re.compile("[\u3400-\u9fff\uac00-\ud7af\u3040-\u30ff\u0600-\u06ff\u0400-\u04ff]")
SUMK = ("รวม", "สรุป", "ทั้งหมด", "ยอดรวม")


def lint(lines):
    txt = "\n".join(lines)
    bad = FOREIGN.findall(txt)
    if bad: return "พบอักษรต่างภาษา: " + "".join(set(bad))
    # consistency: ตัวเลขในบรรทัดสรุป ต้องมีในบรรทัดอื่นด้วย
    others = "\n".join(l for l in lines if not any(k in l for k in SUMK))
    onums = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", others)]
    tot = sum(onums)
    for l in lines:
        if any(k in l for k in SUMK):
            for n in re.findall(r"\d[\d,]*(?:\.\d+)?", l):
                if n not in others and abs(float(n.replace(",", "")) - tot) > 0.01:
                    return f"บรรทัดสรุปมีเลข {n} ที่ไม่พบในเนื้อหาและไม่เท่ากับผลรวม {tot:g} ({l[:40]})"
    return None


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_html(kind, title, lines):
    body = []
    for l in lines:
        if l.startswith("- "):
            body.append(f"<li>{esc(l[2:])}</li>")
        elif l.startswith("# "):
            body.append(f"<h2>{esc(l[2:])}</h2>")
        else:
            body.append(f"<p>{esc(l)}</p>")
    li = "".join(body)
    return f"""<html><head><meta charset='utf-8'><style>
@font-face {{ font-family:Sarabun; src:url(file:///root/hermes_shared/fonts/Sarabun-Regular.ttf); }}
@font-face {{ font-family:Sarabun; src:url(file:///root/hermes_shared/fonts/Sarabun-Bold.ttf); font-weight:bold; }}
body {{ font-family:Sarabun; font-size:11pt; color:#111827; line-height:1.5; margin:0; }}
h1 {{ font-size:18pt; color:#0f2a4a; margin:0 0 2mm; }}
h2 {{ font-size:12.5pt; color:#0f2a4a; margin:4mm 0 1mm; }}
.sub {{ color:#6b7280; font-size:9pt; margin-bottom:4mm; }}
ul {{ padding-left:5mm; }} li {{ margin-bottom:1mm; }}
.top {{ border-bottom:2px solid #0e7c86; padding-bottom:2mm; margin-bottom:4mm; }}
@page {{ size:A4; margin:16mm 15mm; }}
</style></head><body>
<div class="top"><h1>{esc(title)}</h1><div class="sub">{TPL.get(kind, kind)} · {time.strftime('%d/%m/%Y %H:%M')}</div></div>
{li}
</body></html>"""


def mem_avail_mb():
    d = {}
    for l in pathlib.Path("/proc/meminfo").read_text().splitlines():
        k, v = l.split(":", 1); d[k] = int(v.strip().split()[0])
    return (d.get("MemAvailable", 0) + d.get("SwapFree", 0)) // 1024


def main():
    a = sys.argv[1:]
    if len(a) < 3:
        print(__doc__ or "usage: pdf_factory.py TYPE TITLE LINES..."); return 1
    import fcntl
    lock = open("/tmp/ka_pdf_factory.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("busy: pdf_factory กำลังทำงานอยู่"); return 2
    if mem_avail_mb() < 450:
        print(f"RAM ไม่พอ: avail+swap {mem_avail_mb()} MB (<450) — ลองใหม่ทีหลัง"); return 3
    kind, title, lines = a[0], a[1], a[2:]
    err = lint(lines)
    if err:
        print("LINT FAIL:", err); return 1
    OUT.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-zA-Z0-9ก-๙]+", "_", title).strip("_")[:40] or "doc"
    html = pathlib.Path(f"/tmp/pf_{int(time.time())}.html")
    html.write_text(build_html(kind, title, lines), encoding="utf-8")
    pdf = OUT / f"{time.strftime('%Y%m%d_%H%M')}_{slug}.pdf"
    try:
        p = subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage",
                            "--no-pdf-header-footer", f"--print-to-pdf={pdf}", "file://" + str(html)],
                           capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        subprocess.run(["pkill", "-f", f"--print-to-pdf={pdf}"], capture_output=True)
        html.unlink(missing_ok=True)
        print("chrome timeout -> killed"); return 1
    finally:
        if subprocess.run(["pgrep", "-f", f"--print-to-pdf={pdf}"], capture_output=True).returncode == 0:
            subprocess.run(["pkill", "-f", f"--print-to-pdf={pdf}"], capture_output=True)
    html.unlink(missing_ok=True)
    if not pdf.exists():
        print("chrome fail:", (p.stderr or "")[-200:]); return 1
    print("PDF:", pdf, pdf.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
