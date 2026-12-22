#!/usr/bin/env python3
"""textcut.py — ตัดข้อความยาวโดยไม่ตัดกลางบรรทัด + ใส่ marker บอกว่าเหลือเท่าไร
ใช้ร่วมกันทุกสคริปต์ที่ส่ง digest เข้าโมเดล (กันโมเดลสรุปผิดว่าไฟล์ต้นฉบับขาดหาย)
"""
MARK = "\n[[ตัดเนื้อหา {n} ตัวอักษรที่เหลือ{kind}]]"


def cut_lines(t, cap, mark=True, kind="ของไฟล์นี้"):
    """คืน t ที่ตัดไม่เกิน cap ตัวอักษร โดยตัดที่ขอบบรรทัดเสมอ (+ marker ถ้าถูกตัด)"""
    if t is None:
        return ""
    if cap is None or len(t) <= cap:
        return t
    head = t[:cap]
    nl = head.rfind("\n")
    if nl > 0:
        head = head[:nl]
    return head + (MARK.format(n=len(t) - len(head), kind=kind) if mark else "")
