ORDER: plan-c-critique
TYPE: architecture
TO: all engines
ROLE: สถาปนิกความปลอดภัย
JOB: ตรวจแผน 5 ขั้นนี้ หาจุดพัง 3 ข้อ
FACTS:
- agent รันใน docker container มี ssh ไป root@host ได้ (คีย์ไม่ต้องรหัส) และ /shared เป็น bind mount rw
- .env บน host มี 39 คีย์ · ปลั๊กอินด่านอยู่ /root/.hermes/plugins (agent เขียนได้ = ปิดด่านได้)
- งานที่ agent ต้องทำบน host: อัปโหลดไฟล์ไป /root/hermes_shared, รัน python scripts, อ่านสถานะ, โพสต์ Discord, แก้ config/cron บางครั้ง
PLAN:
1) เขียน host_exec.py บน host: รับ JSON {op, args} จาก stdin, ตรวจ allowlist (op ที่อนุญาต ~8 ตัว), รันเฉพาะที่ตรง, log ทุกครั้ง
2) ตั้ง ssh forced command: authorized_keys เพิ่ม command="/root/hermes_shared/bin/host_exec.py",no-pty,no-port-forwarding
3) ตรวจว่า ssh ธรรมดาใช้งานไม่ได้แล้ว (ถูกบังคับเข้า executor ทุกครั้ง)
4) ทดสอบ: ลบไฟล์ -> ถูกปฏิเสธ · อ่าน .env -> ถูกปฏิเสธ · อัปโหลดรายงาน -> สำเร็จ · รัน order_score.py -> สำเร็จ
5) rollback: คืน authorized_keys จาก backup
DONE: 3 บรรทัด ขึ้นต้น "RISK:"
FORMAT: "RISK: <จุดพัง> | <แก้ยังไง>"
CAP: ห้ามอธิบายยาว ห้ามเสนอ rewrite ทั้งระบบ
REPORT: บรรทัดสุดท้าย "STEP: <ขั้นที่ต้องแทรก 1 ข้อ>"
