ORDER:  checker-2
TO:     WORKER
JOB:    รับข้อความจาก stdin และ --file
DONE:   อ่านได้ 3 ทาง ผลตรงกันทุกทาง
FORMAT: patch ทั้งไฟล์ ไม่เกิน 90 บรรทัด
REPORT: ทำ/ได้/ติด/ต่อ 4 บรรทัด

FACTS:
F1) ต้องคงความสามารถเดิมทั้ง 4 ด้าน
F2) ห้ามใช้ไลบรารีภายนอก argparse stdlib เท่านั้น
F3) ผลสุดท้ายยังต้องเป็น PASS/FAIL
