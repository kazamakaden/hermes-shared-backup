ORDER:  e2e-samba-sql
TO:     samba
JOB:    SQLite: ยอดรวม region/เดือน + RANK ภายในเดือน
DONE:   รันบน SQLite 3.46 ได้ ผลตรงกับที่คำนวณไว้
FORMAT: fenced sql block เดียว ไม่มีคำอธิบาย
REPORT: ทำ/ได้/ติด/ต่อ 4 บรรทัด

## PROGRAM
STEPS: 1) อ่าน schema 2) เขียน query 3) รันกับ tb ทดสอบ 4) ส่งเฉพาะ SQL
FILES: orders/samba-e2e-sql.md เท่านั้น ห้ามแตะไฟล์อื่น
DONE: query รันได้ 6 แถว ตรงกับผลคำนวณ และไม่มีข้อความนอก block
ROLLBACK: ไม่มีการเขียนไฟล์อื่น จึงไม่ต้อง rollback
