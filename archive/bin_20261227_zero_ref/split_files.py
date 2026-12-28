#!/usr/bin/env python3
"""split_files.py — แยกไฟล์จากข้อความที่ AI ตอบ (รองรับ // FILE:, # FILE:, #### FILE:, ``` fences ซ้อน)
usage: python3 bin/split_files.py <response.md> --out-dir DIR [--list]
พิมพ์รายชื่อไฟล์ที่เขียน + ขนาด
"""
import argparse, pathlib, re, sys


def strip_outer_fence(text):
    m = re.match(r"\s*```[a-zA-Z0-9_+-]*\n(.*?)(?:\n```\s*)?$", text, re.S)
    return m.group(1) if m else text


MARKER = re.compile(r"^\s*(?://|#|<!--|####|--)\s*FILE:\s*(.+?)\s*(?:-->)?\s*$", re.I)
CLOSE = re.compile(r"^\s*```\s*$")


def split(text):
    """คืน dict path -> content"""
    text = re.sub(r"\*\*FILE:\s*(.+?)\*\*", r"// FILE: \1", text)   # รองรับ **FILE: x**
    text = re.sub(r"^\s*FILE:\s*(.+)$", r"// FILE: \1", text, flags=re.M)
    body = strip_outer_fence(text)
    files, cur, buf, in_fence = {}, None, [], False
    for line in body.splitlines():
        m = MARKER.match(line)
        if m:
            if cur is not None:
                files[cur] = "\n".join(buf).strip()
            name = re.sub(r"[*`]", "", m.group(1)).strip()
            cur, buf = name, []
            continue
        if CLOSE.match(line):
            in_fence = False
            continue
        if line.strip().startswith("```"):
            in_fence = True
            continue
        if cur is not None:
            buf.append(line)
    if cur is not None:
        files[cur] = "\n".join(buf).strip()
    # ถ้าไม่มี marker เลย: แยกตาม code fence ทีละบล็อก
    if not files:
        blocks = re.findall(r"```[a-zA-Z0-9_+-]*\n(.*?)```", body, re.S)
        for i, b in enumerate(blocks, 1):
            files[f"block_{i}.txt"] = b.strip()
    return {k: v for k, v in files.items() if v.strip()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("response")
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    files = split(pathlib.Path(a.response).read_text(encoding="utf-8", errors="replace"))
    if not files:
        print("ไม่พบไฟล์ในผลลัพธ์")
        return 1
    d = pathlib.Path(a.out_dir)
    d.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        target = d / name.lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content + "\n", encoding="utf-8")
        print(f"{name:<32}{len(content):>7} chars")
    print(f"\nแยกได้ {len(files)} ไฟล์ → {d}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
