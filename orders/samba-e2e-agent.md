ORDER: e2e-samba-01
TYPE: agent
kind: agent
TO: samba
ROLE: engine test
WHY: ยืนยันว่า samba รับงานผ่าน samba_engine.py ได้จริงหลังขึ้น chain
JOB: ตอบ JSON {"engine":"samba","ok":true,"sum":<7+5>} เท่านั้น ไม่มีข้อความอื่น
INPUT: ไม่มี
FACTS: probe 16 พ.ย. 2026 = matrix 22/22
DONE: ได้ JSON 3 คีย์ valori ถูก
FORMAT: JSON บรรทัดเดียว
CAP: 1 บรรทัด
REPORT: 4 บรรทัด
