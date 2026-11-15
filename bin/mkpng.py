#!/usr/bin/env python3
"""mkpng.py — สร้าง PNG ทดสอบ (ไม่ใช้ไลบรารีภายนอก) เพื่อทดสอบ vision แบบมีคำตอบตายตัว
usage: python3 bin/mkpng.py <out.png>
ภาพ: พื้นหลังกรม 3 กล่องสี (แดง เขียว น้ำเงิน) + แถบขาวล่าง + วงกลมเหลือง
"""
import struct, sys, zlib

W, H = 800, 400
bg = (11, 17, 32)


def px(x, y):
    # แถบขาวล่าง (y 340-400)
    if y >= 340:
        return (255, 255, 255)
    # กล่อง 3 ใบ y 120-260, กว้าง 160 เว้น 40
    boxes = [(60, (220, 38, 38)), (280, (22, 163, 74)), (500, (37, 99, 235))]
    if 120 <= y <= 260:
        for x0, col in boxes:
            if x0 <= x < x0 + 160:
                return col
    # วงกลมเหลืองกลาง-ขวาบน (cx=700, cy=70, r=40)
    cx, cy, r = 700, 70, 40
    if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
        return (250, 204, 21)
    return bg


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "out/vision_test.png"
    raw = bytearray()
    for y in range(H):
        raw.append(0)                      # filter type 0
        for x in range(W):
            raw.extend(px(x, y))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    open(out, "wb").write(png)
    print(f"{out} · {len(png)} bytes · {W}x{H}")


if __name__ == "__main__":
    main()
