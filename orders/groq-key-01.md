ORDER:  groq-key-01
TYPE:   research
TO:     RESEARCHER
JOB:    หาสาเหตุที่คีย์ groq คืน invalid_api_key
DONE:   รายงานสาเหตุที่เป็นไปได้ + วิธีตรวจ + วิธีกันซ้ำ
FORMAT: markdown 5 ส่วน ตาม research.py
REPORT: ทำ/ได้/ติด/ต่อ 4 บรรทัด
FACTS: digest มี 5 แหล่ง (Groq docs 2, LeakWatch, Neural Base, วัดเอง)
CAP: ห้ามแต่งสาเหตุที่ไม่มีใน digest · 1 รอบ

## คำถามที่ต้องตอบ
1) 401 invalid_api_key เกิดจากอะไรได้บ้าง (เรียงตามโอกาส)
2) หลักฐานของเราบอกอะไร (คีย์ 1 ตาย คีย์ 2 ใช้ได้)
3) วิธีตรวจให้รู้แน่ว่าคีย์ถูก revoke หรือแค่ใส่ผิดที่
4) วิธีกันไม่ให้เกิดซ้ำในทีม agent
