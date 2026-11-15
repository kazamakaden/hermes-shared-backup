# รายงานวิจัย: วิเคราะห์ ORDER ที่ไม่ผ่าน gate และจัดกลุ่มสาเหตุ

**REPORT สั้น (ทำ/ได้/ติด/ต่อ)**  
- ทำ: วิเคราะห์ digest คำสั่ง order-audit-01 ทั้งหมด 81 ไฟล์  
- ได้: สรุป PASS/FAIL และจัดกลุ่มสาเหตุ 4 กลุ่ม + 3 งานแก้ด่วน  
- ติด: digest ไม่มี URL ต้นทาง และไม่เปิดเผยชื่อไฟล์กลุ่ม 20/100 ครบทั้ง 24 ใบ  
- ต่อ: แก้ header 3 ไฟล์ที่คะแนน ≥70 ก่อน  

## 1. บทสรุปผู้บริหาร
จาก digest มี ORDER ทั้งหมด 81 ไฟล์ ผ่าน gate 24 ไฟล์ ไม่ผ่าน 57 ไฟล์ คิดเป็นอัตราผ่าน 29.6%  
กลุ่มที่คะแนน ≥70 แต่ header ไม่ผ่านมี 3 ใบ แก้ได้ทันที คือ checker-1.md, demo-header.md และ growth-review.md  
กลุ่มไม่ผ่านที่มีคะแนน 20/100 มีจำนวนมาก 24 ใบ ส่วนกลุ่มคะแนนอื่นที่ต่ำกว่า 70 รวม 30 ใบ  
สาเหตุหลักจาก digest คือ header ไม่ครบ/เกิน 50 ตัวอักษร และคะแนน order_score.py ต่ำกว่า 70  

## 2. ข้อค้นพบสำคัญ
- อัตราผ่าน gate 29.6%: PASS 24 จาก 81, FAIL 57 — [RAW WEB DIGEST]  
- กลุ่มคะแนนสูงแต่ header ไม่ผ่าน 3 ใบ:  
  - checker-1.md score 75/100: JOB 81, DONE 345, FORMAT 152 ตัวอักษร — [RAW WEB DIGEST]  
  - demo-header.md score 85/100: DONE 63 ตัวอักษร — [RAW WEB DIGEST]  
  - growth-review.md score 91/100: DONE 71 ตัวอักษร + ขาดช่อง ORDER — [RAW WEB DIGEST]  
- กลุ่มคะแนน 20/100 มี 24 ใบ รวมไฟล์ TASK_TEMPLATE.md, _hello.md, b2b_median_bug.md, ตระกูล fight-* และ hello_* 12 ใบ — [RAW WEB DIGEST]  
- กติกาที่ทำให้ FAIL: header ต้องมี ORDER, TO, JOB, DONE, FORMAT, REPORT; แต่ละช่องไม่เกิน 50 ตัวอักษร; score ≥70 — [RAW WEB DIGEST]  
- ตัวอย่างที่ผ่านแล้ว: orders/stack-cost-01.md score 100, orders/checker-1_v2.md score 76, orders/groq-key-01.md PASS — [RAW WEB DIGEST]  

## 3. ตัวเลข/ราคา
- ไฟล์ทั้งหมด 81 ไฟล์  
- PASS 24 ไฟล์  
- FAIL 57 ไฟล์  
- อัตราผ่าน 29.6%  
- การกระจายคะแนนของกลุ่ม FAIL:  
  - 20/100: 24 ใบ  
  - 61/100: 12 ใบ  
  - 66/100: 8 ใบ  
  - 15/100: 5 ใบ  
  - 41/100: 5 ใบ  
  - 75/100: 1 ใบ  
  - 85/100: 1 ใบ  
  - 91/100: 1 ใบ  
- ความยาว header เกิน 50 ตัวอักษร:  
  - checker-1.md: JOB 81, DONE 345, FORMAT 152  
  - demo-header.md: DONE 63  
  - growth-review.md: DONE 71  
- ไม่พบข้อมูลราคาหรือค่าใช้จ่ายใน digest  

## 4. ข้อมูลที่ยังไม่ยืนยัน หรือข้อขัดแย้ง
- digest ไม่มี URL ต้นทาง จึงไม่สามารถเปิดสอบไฟล์รายใบหรือยืนยันคะแนนดิบซ้ำได้  
- กลุ่มคะแนน 20/100 จำนวน 24 ใบ เปิดเผยชื่อไฟล์เพียงบางส่วนเท่านั้น ยังมี “และอื่น ๆ” ที่ไม่ระบุครบ  
- ไม่พบข้อขัดแย้งเชิงตัวเลขใน digest  

## 5. คำแนะนำเชิงปฏิบัติ 3 ข้อ
1. แก้ header checker-1.md: ลด JOB/DONE/FORMAT ให้ไม่เกิน 50 ตัวอักษร  
2. แก้ header demo-header.md: ลด DONE ให้ไม่เกิน 50 ตัวอักษร  
3. แก้ header growth-review.md: ลด DONE ให้ไม่เกิน 50 ตัวอักษร และเพิ่มช่อง ORDER ให้ครบ  

## 6. แหล่งอ้างอิงท้ายรายงาน
- RAW WEB DIGEST — audit ORDER 81 ใบ (15 พ.ย. 2026, รัน dispatch_gate จริงทุกไฟล์)  
- check_header.py v3 — เกณฑ์ header  
- order_score.py — เกณฑ์คะแนน  
- ตัวอย่างไฟล์ใน digest: orders/stack-cost-01.md, orders/checker-1_v2.md, orders/groq-key-01.md  
- ไม่พบ URL ใน digest