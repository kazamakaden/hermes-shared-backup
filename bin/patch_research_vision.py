#!/usr/bin/env python3
"""patch_research_vision.py — รันบน HOST: ให้ deepseek() อ่านภาพได้ (multimodal)
วิธีใช้: เขียน path รูป (ใต้ /root/hermes_shared) ลง growth/quota/image.txt ก่อนเรียก
        ถ้าไฟล์ไม่มี = ทำงานแบบข้อความล้วนเหมือนเดิม
usage: python3 /root/hermes_shared/bin/patch_research_vision.py [--apply] [--path FILE]
"""
import hashlib, pathlib, shutil, sys

P = pathlib.Path("/root/hermes_shared/bin/research.py")
if "--path" in sys.argv:
    P = pathlib.Path(sys.argv[sys.argv.index("--path") + 1])

OLD = '''    body = {"model": model, "messages": [{"role": "user", "content": prompt}]}'''
NEW = '''    # multimodal: ถ้ามี growth/quota/image.txt ชี้ไฟล์รูป จะแนบไปด้วย (base64 data URL)
    img_note = ""
    imgf = pathlib.Path("/root/hermes_shared/growth/quota/image.txt")
    if imgf.is_file():
        ipath = pathlib.Path(imgf.read_text(encoding="utf-8").strip())
        base = pathlib.Path("/root/hermes_shared")
        if ipath.is_file() and str(ipath.resolve()).startswith(str(base) + "/") and ipath.stat().st_size <= 8 * 1024 * 1024:
            raw = ipath.read_bytes()
            mt = "image/png" if raw[:4] == b"\\x89PNG" else ("image/jpeg" if raw[:2] == b"\\xff\\xd8" else "image/webp")
            b64 = base64.b64encode(raw).decode()
            content = [{"type": "text", "text": prompt},
                       {"type": "image_url", "image_url": {"url": f"data:{mt};base64,{b64}"}}]
            body = {"model": model, "messages": [{"role": "user", "content": content}]}
            img_note = f" [image {ipath.name} {len(raw)}b]"
        else:
            body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    else:
        body = {"model": model, "messages": [{"role": "user", "content": prompt}]}'''


def main():
    apply = "--apply" in sys.argv
    t = P.read_text(encoding="utf-8")
    if OLD not in t:
        print("SKIP: ไม่พบบล็อก body เดิม (อาจแก้แล้ว)")
        return 1
    t2 = t.replace(OLD, NEW, 1)
    if "import base64" not in t2:
        t2 = t2.replace("import json, os, subprocess, sys, pathlib", "import base64, json, os, subprocess, sys, pathlib", 1)
    import ast
    try:
        ast.parse(t2)
    except SyntaxError as e:
        print("FAIL: syntax จะพัง — ไม่เขียน:", e)
        return 2
    if not apply:
        print("--- dry-run: เพิ่ม multimodal (อ่าน path จาก growth/quota/image.txt) — syntax ผ่าน")
        return 0
    shutil.copy2(P, P.with_suffix(".py.bak8"))
    P.write_text(t2, encoding="utf-8")
    print(f"OK · sha256={hashlib.sha256(P.read_bytes()).hexdigest()}")
    print("""
อัปเดต manifest:
chmod 600 /usr/local/sbin/host_exec.manifest && python3 -c "import hashlib,json,pathlib;mp=pathlib.Path('/usr/local/sbin/host_exec.manifest');rp=pathlib.Path('/root/hermes_shared/bin/research.py');d=json.loads(mp.read_text());d['research.py']=hashlib.sha256(rp.read_bytes()).hexdigest();mp.write_text(json.dumps(d,indent=1));print('manifest ->',d['research.py'])" && chmod 400 /usr/local/sbin/host_exec.manifest
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
