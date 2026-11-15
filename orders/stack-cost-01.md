ORDER:  stack-cost-01
TYPE:   research
TO:     RESEARCHER
JOB:    หา stack โมเดลถูกสุดที่ยังทำงานได้จริง
DONE:   รายงาน 5 ส่วน + ตัวเลขราคา + 3 ข้อแนะนำ
FORMAT: markdown หัวข้อ 1-6 ตามที่ research.py กำหนด
REPORT: ทำ/ได้/ติด/ต่อ 4 บรรทัด
FACTS: digest มี 6 แหล่ง (benchlm, standardcompute, megaoneai, nops, Google, วัดเอง)
CAP: ห้ามแต่งตัวเลข · ใช้เฉพาะใน digest · 1 รอบ

## คำถามที่ต้องตอบ
1) โมเดลที่ถูกที่สุดที่ยังใช้งานจริงได้ (production-grade) ราคาเท่าไหร่
2) ถูกสุดระดับ frontier ราคาเท่าไหร่
3) ถ้าทีม agent รันทั้งวัน ควรเลือก per-token หรือ flat-rate เพราะอะไร
4) ข้อควรระวังเรื่องราคาที่จะขึ้นในอนาคต
5) คำแนะนำ 3 ข้อสำหรับทีม שלנו (มี gemini ฟรี, groq, deepseek)

## EVIDENCE
ทุกตัวเลขต้องอ้าง [url] จาก digest
