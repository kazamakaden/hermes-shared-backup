ORDER:  checker-1-v2
TO:     WORKER
JOB:    เขียน bin/check_output.py ตรวจข้อความก่อนส่งงาน
DONE:   จับ 4 ประเภท + PASS/FAIL บรรทัดท้าย + exit 0/1
FORMAT: ไฟล์เดียว ไม่เกิน 80 บรรทัด ใช้ argparse
REPORT: ทำ/ได้/ติด/ต่อ 4 บรรทัด

## FACTS
- F1) argparse + stdlib เท่านั้น
- F2) ห้ามเรียก API ภายนอก
- F3) whitelist ตัวเลขรับผ่าน --nums (คั่นด้วยช่องว่าง)

## DONE (ละเอียด)
1) ตัวอักษรต่างประเทศ (จีน/โปแลนด์/รัสเซีย)
2) คำเปรียบเทียบ (ที่สุด/ดีกว่า/เร็วขึ้น/การันตี/100%/คุ้มค่า)
3) testimonial ปลอม (ผมเคย/ฉันเคย/ลูกค้าของเรา/หลายคนบอก)
4) ตัวเลขนอก whitelist
5) บรรทัดสุดท้าย PASS หรือ FAIL เท่านั้น, exit 0=PASS 1=FAIL

## CAP
- 1 รอบ, 300 วินาที, ห้ามเพิ่ม dependency

## EVIDENCE
- ทดสอบ 3 เคส: ข้อความสะอาด = PASS, มี superlative = FAIL, มีเลขเถื่อน = FAIL
