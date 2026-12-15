ORDER: harness-plan-01
TYPE: plan
TO: dsh
ROLE: PLANNER
WHY: ทีมต้องมีแผนเสียบ Pi/Ness ก่อนใช้จริง
JOB: เขียนแผน 1 หน้าแบ่งงาน 3 เครื่องมือ
INPUT: engines/HARNESS_PI_NESS.md + SECRETARY_MODE.md
FACTS: Pi 1.6.0 · Ness 0.2.4 · dsh 0.2.2
DONE: แผน ≤60 บรรทัด มีตาราง+ลำดับขั้น+จุดอนุมัติ
FORMAT: md 3 หัวข้อ: สรุป/ตาราง/ลำดับขั้น
CAP: 1 ไฟล์ ห้ามแตะไฟล์ระบบ
REPORT: 4 บรรทัด ทำ/ได้/ติด/ต่อ

## PROGRAM
STEPS: 1 อ่าน INPUT 2 เขียนแผน 3 ตรวจ ≤60 บรรทัด 4 รายงาน 4 บรรทัด
FILES: /shared/engines/HARNESS_PI_NESS.md, /shared/SECRETARY_MODE.md (อ่านเท่านั้น)
DONE: แผนมีตารางงาน→เครื่องมือ + ลำดับขั้น + จุดอนุมัติ
ROLLBACK: ลบไฟล์แผนที่สร้าง ไม่แตะไฟล์อื่น
