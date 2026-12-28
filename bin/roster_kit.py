#!/usr/bin/env python3
"""roster_kit.py — เครื่องมือใบรายชื่อจาก master xlsx (std lib เท่านั้น)
usage:
  roster_kit.py list                      # ดูทุกกลุ่ม (ระดับ/สาขา/กลุ่ม/ครู/จำนวน)
  roster_kit.py find <ข้อความ>            # ค้นรหัส/ชื่อ/กลุ่ม จาก master
  roster_kit.py diff <ไฟล์.xlsx|.csv|.txt>  # เทียบรายชื่อ: ใครขาด/เกิน เทียบกับ master
  roster_kit.py csv <คำในชื่อกลุ่ม> [out]  # ส่งออกกลุ่มเป็น CSV (เปิด Excel ได้)"""
import csv, html, os, pathlib, re, sys, zipfile

SH = pathlib.Path("/root/hermes_shared") if pathlib.Path("/root/hermes_shared/bin").is_dir() else pathlib.Path("/shared")
MASTER = SH / "out" / "ใบรายชื่อ_ทุกกลุ่ม_ALL_DATA_212.xlsx"
OUT = SH / "out"


def sheets(path):
    """คืน {sheetN: xml}"""
    z = zipfile.ZipFile(path)
    return {n: z.read(n).decode("utf-8", "replace") for n in z.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)}


def row_vals(body):
    return [html.unescape(x) for x in re.findall(r"<t[^>]*>(.*?)</t>", body) + re.findall(r"<v>(.*?)</v>", body)]


def sheet_map(path):
    """ชื่อชีต -> ไฟล์ xml จริง (workbook.xml + rels)"""
    z = zipfile.ZipFile(path)
    wb = z.read("xl/workbook.xml").decode("utf-8", "replace")
    rels = z.read("xl/_rels/workbook.xml.rels").decode("utf-8", "replace")
    rid2t = {}
    for el in re.findall(r"<Relationship [^>]+>", rels):
        rid = re.search(r'Id="([^"]+)"', el); tg = re.search(r'Target="([^"]+)"', el)
        if rid and tg:
            t = tg.group(1).lstrip("/")
            rid2t[rid.group(1)] = t if t.startswith("xl/") else "xl/" + t
    out = {}
    for el in re.findall(r"<sheet [^>]+>", wb):
        nm = re.search(r'name="([^"]+)"', el); rid = re.search(r'r:id="([^"]+)"', el)
        if nm and rid and rid.group(1) in rid2t:
            out[html.unescape(nm.group(1))] = rid2t[rid.group(1)]
    return out


def parse_master(path=MASTER):
    """คืน list ของ dict: level, major, group, teacher, count, sheet, students[(id,name)]"""
    xs = sheets(path)
    sm = sheet_map(path)
    index_xml = xs.get("xl/worksheets/sheet1.xml", "")
    groups = []
    for rn, body in re.findall(r'<row r="(\d+)"[^>]*>(.*?)</row>', index_xml):
        v = row_vals(body)
        if rn == "1" or len(v) < 5 or v[0].isdigit() or not (v[0].startswith("ปว") or v[0] == "ตกค้าง"):
            continue
        nums = [x for x in v[4:] if x.isdigit()]
        if v[0] == "ตกค้าง":
            g = {"level": "ตกค้าง", "major": v[1], "group": "-", "teacher": v[2], "sheet": v[3],
                 "count": nums[-1] if nums else "1", "students": []}
        else:
            g = {"level": v[0], "major": v[1], "group": v[2], "teacher": v[3],
                 "sheet": next((x for x in v if not x.isdigit() and x is not v[3] and x.startswith(v[0]) and x != v[0]), ""),
                 "count": nums[-1] if nums else "0", "students": []}
        groups.append(g)
    for i, g in enumerate(groups):
        xml = xs.get(sm.get(g["sheet"], ""), "") or xs.get(f"xl/worksheets/sheet{i + 2}.xml", "")
        for body in re.findall(r"<row[^>]*>(.*?)</row>", xml):
            v = row_vals(body)
            sid = next((x for x in v if re.fullmatch(r"\d{11}", x)), "")
            if not sid:
                continue
            name = next((x for x in v if re.search(r"[\u0e00-\u0e7f]", x) and "วิทยาลัย" not in x and "โครงการ" not in x), "")
            g["students"].append((sid, name))
    return groups


def ids_in(path):
    p = pathlib.Path(path)
    ids = set()
    if p.suffix.lower() == ".xlsx":
        for xml in sheets(p).values():
            for body in re.findall(r"<row[^>]*>(.*?)</row>", xml):
                for v in row_vals(body):
                    if re.fullmatch(r"\d{11}", v):
                        ids.add(v)
    else:
        for m in re.finditer(r"\d{11}", p.read_text(encoding="utf-8", errors="replace")):
            ids.add(m.group(0))
    return ids


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); return 0
    cmd = a[0]
    if cmd == "list":
        for g in parse_master():
            print(f"{g['level']:6} {g['major']:24} กลุ่ม {g['group']:>2} · {g['teacher']} · {g['count']} คน")
        return 0
    if cmd == "find":
        q = " ".join(a[1:])
        for g in parse_master():
            hit_g = q in (g["level"] + g["major"]) or q == g["group"] or q in g["teacher"]
            for sid, name in g["students"]:
                if q in sid or q in name:
                    print(f"{sid} {name} · {g['level']} {g['major']} กลุ่ม {g['group']} · {g['teacher']}")
            if hit_g:
                print(f"[กลุ่ม] {g['level']} {g['major']} กลุ่ม {g['group']} · {g['teacher']} · {g['count']} คน · {len(g['students'])} แถว")
        return 0
    if cmd == "diff" and len(a) > 1:
        have = ids_in(a[1])
        master = parse_master()
        lv = a[a.index("--level") + 1] if "--level" in a else None
        mj = a[a.index("--major") + 1] if "--major" in a else None
        gr = a[a.index("--group") + 1] if "--group" in a else None
        if lv or mj or gr:
            master = [g for g in master if (not lv or lv in g["level"]) and (not mj or mj in g["major"])
                      and (not gr or str(g["group"]) == gr)]
        allm = {sid: (name, g) for g in master for sid, name in g["students"]}
        missing = [sid for sid in allm if sid not in have]
        extra = [sid for sid in have if sid not in allm]
        print(f"master {len(allm)} คน ({len(master)} กลุ่ม) · ไฟล์ {len(have)} คน · ขาด {len(missing)} · เกิน {len(extra)}")
        if lv or mj or gr or len(missing) <= 60:
            for sid in missing[:200]:
                name, g = allm[sid]
                print(f"  ขาด {sid} {name} · {g['level']} {g['major']} กลุ่ม {g['group']}")
        else:
            by_t = {}
            for sid in missing:
                g = allm[sid][1]
                by_t[(g["teacher"], g["level"], g["major"], g["group"])] = by_t.get((g["teacher"], g["level"], g["major"], g["group"]), 0) + 1
            for (t, l, m, g), n in sorted(by_t.items(), key=lambda x: -x[1])[:12]:
                print(f"  ขาด {n:>2} คน · {l} {m} กลุ่ม {g} · {t}")
        for sid in extra[:50]:
            print(f"  เกิน {sid} (ไม่อยู่ใน master)")
        if missing:
            out = OUT / "roster_missing.csv"
            with open(out, "w", newline="", encoding="utf-8-sig") as fh:
                w = csv.writer(fh); w.writerow(["รหัสประจำตัว", "ชื่อ-นามสกุล", "ระดับ", "สาขาวิชา", "กลุ่มที่", "ครูที่ปรึกษา"])
                for sid in missing:
                    name, g = allm[sid]
                    w.writerow([sid, name, g["level"], g["major"], g["group"], g["teacher"]])
            print("เขียนรายการที่ขาด:", out)
        return 0
    if cmd == "csv" and len(a) > 1:
        q = a[1]
        outdir = pathlib.Path(a[2]) if len(a) > 2 else OUT
        outdir.mkdir(parents=True, exist_ok=True)
        n = 0
        for g in parse_master():
            if q not in (g["level"] + g["major"]) and q != g["group"]:
                continue
            fn = outdir / f"ใบรายชื่อ_{g['sheet'] or g['level']}_{g['major'].replace('/', '_')}_กลุ่ม{g['group']}_{g['teacher'].split()[0]}.csv"
            with open(fn, "w", newline="", encoding="utf-8-sig") as fh:
                w = csv.writer(fh)
                w.writerow([f"level/สาขา: {g['major']} ({g['level']}) กลุ่ม {g['group']} ครู {g['teacher']}"])
                w.writerow(["ที่", "รหัสประจำตัว", "ชื่อ - นามสกุล", "ลงชื่อ"])
                for i, (sid, name) in enumerate(g["students"], 1):
                    w.writerow([i, sid, name, ""])
            n += 1; print("export:", fn)
        print("groups:", n)
        return 0
    print(__doc__); return 0


if __name__ == "__main__":
    sys.exit(main())
