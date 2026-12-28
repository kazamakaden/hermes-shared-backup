#!/usr/bin/env python3
"""roster_pdf.py — สร้าง PDF ตารางเซ็นชื่อ A4 (ไทย) จาก master roster ผ่าน Chrome headless
usage: roster_pdf.py <คำค้นกลุ่ม> [--out file.pdf]   เช่น roster_pdf.py "ปวส1สทล1 ปกติ"
       roster_pdf.py --all-notice "ชื่อกิจกรรม" "วัน/สถานที่"   (ทุกกลุ่ม)"""
import html, os, pathlib, subprocess, sys, tempfile

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
sys.path.insert(0, str(SH / "bin"))
FONT = SH / "fonts" / "Sarabun-Regular.ttf"
CHROME = "/usr/bin/google-chrome"


def build(g, title, sub):
    rows = "\n".join(
        f"<tr><td class=n>{i}</td><td class=c>{html.escape(sid)}</td><td>{html.escape(name)}</td><td></td><td></td></tr>"
        for i, (sid, name) in enumerate(g["students"], 1))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family:Sarabun; src:url(file://{FONT}); }}
@page {{ size: A4; margin: 12mm; }}
body {{ font-family:Sarabun; font-size:11pt; color:#111; }}
h1 {{ font-size:15pt; margin:0 0 1mm; text-align:center; }}
.meta {{ text-align:center; font-size:10pt; margin-bottom:3mm; }}
h2 {{ font-size:12pt; margin:2mm 0; }}
table {{ width:100%; border-collapse:collapse; }}
th,td {{ border:1px solid #333; padding:1.6mm 1.5mm; font-size:10pt; }}
th {{ background:#eef2f7; }}
td.n,td.c {{ text-align:center; width:14mm; }}
tr {{ page-break-inside: avoid; }}
</style></head><body>
<h1>{html.escape(title)}</h1>
<div class="meta">{html.escape(sub)}</div>
<h2>ระดับ/สาขา: {html.escape(g['major'])} ({html.escape(g['level'])}) กลุ่ม {html.escape(str(g['group']))} · ครูที่ปรึกษา: {html.escape(g['teacher'])}</h2>
<table><thead><tr><th>ที่</th><th>รหัสประจำตัว</th><th>ชื่อ - นามสกุล</th><th>เวลา</th><th>ลายมือชื่อ</th></tr></thead>
<tbody>{rows}</tbody></table></body></html>"""


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); return 0
    import roster_kit as rk
    out = a[a.index("--out") + 1] if "--out" in a else str(SH / "out" / "roster_signin.pdf")
    q = a[0]
    groups = [g for g in rk.parse_master() if q in (g["level"] + g["major"] + g["sheet"]) or q == g["group"]]
    if not groups:
        print("ไม่พบกลุ่ม:", q); return 1
    title = "ใบลงทะเบียนเข้าร่วมกิจกรรม"
    sub = "วิทยาลัยเทคนิคอุดรธานี"
    parts = [build(g, title, sub) for g in groups[:1]]
    tmpdir = pathlib.Path(tempfile.mkdtemp(prefix="rpdf_"))
    pdfs = []
    for i, part in enumerate(parts):
        hp = tmpdir / f"p{i}.html"; hp.write_text(part, encoding="utf-8")
        pdp = pathlib.Path(out) if len(parts) == 1 else pathlib.Path(out).with_name(f"{pathlib.Path(out).stem}_{i}.pdf")
        r = subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                            f"--print-to-pdf={pdp}", "file://" + str(hp)], capture_output=True, text=True, timeout=120)
        if pdp.exists():
            pdfs.append(str(pdp))
        else:
            print("chrome fail:", (r.stderr or r.stdout)[-200:])
    print("PDF:", ", ".join(pdfs) if pdfs else "ล้มเหลว")
    return 0 if pdfs else 1


if __name__ == "__main__":
    sys.exit(main())
