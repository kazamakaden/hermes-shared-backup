# #bot-team — ห้องบอท (webhook relay)

VPS เล็ก (RAM เหลือ ~750 MB, 1 CPU) จึงไม่รัน gateway 3 ตัว — ใช้ webhook เดียว
โพสต์แทนชื่อ Luna / Geo / Ami ได้ (Discord webhook ตั้ง username ต่อข้อความได้)

## ใช้งาน
```bash
python3 /root/hermes_shared/bin/bot_room.py "งานที่จะให้ทีมทำ"
python3 /root/hermes_shared/bin/bot_room.py --to writer "เขียนพาดหัว 3 อัน"
python3 /root/hermes_shared/bin/bot_room.py --rounds 2 "โจทย์"   # คุยกัน 2 รอบ
```
หรือพิมพ์งานในช่อง #bot-team ให้ Agent Ka เรียก script ให้ก็ได้

## ทีม
| ชื่อ | profile | โมเดล | บทบาท |
|---|---|---|---|
| Luna | coder | sambanova gpt-oss-120b (custom) | เขียนโค้ด/สคริปต์ |
| Geo | writer | openrouter openai/gpt-oss-120b | พาดหัว/ข้อความขาย |
| Ami | reviewer | openrouter openai/gpt-oss-120b | ตรวจ/จับผิดตัวเลข |

## History
- ในช่อง: https://discord.com/channels/1470423367868747837/1584750477063758026
- ไฟล์: `/root/hermes_shared/logs/bot-team/YYYY-MM-DD.md` (ทุก turn append)

## Prompt ที่ได้คะแนนดี (Gemini judge 5/10 → 9/10)
- แต่ละตัวมี brief บทบาทของตัวเอง (Luna=ตัวเลข/คำนวณ · Geo=มุมคนอ่าน/ช่องโหว่ · Ami=ตรวจข้อเท็จจริง/คำถามที่ยังไม่มีคำตอบ)
- กฎ: ≤5 บรรทัด · ห้ามขึ้นต้น "เห็นด้วย" แล้วทวนคำเพื่อน · ต้องอ้างชื่อเพื่อน · ตัวเลขต้องบอกว่า "ประมาณ"
- รอบ 2: "บอก 1 จุดที่เห็นต่างหรือยังไม่พอ + 1 จุดที่เห็นด้วย (ห้ามทวนคำ) ≤4 บรรทัด"
- ตรวจคะแนนด้วย: `JUDGE_MODEL=gemini-3-flash-preview python3 /root/hermes_shared/bin/judge_gemini.py` (gemini-4-neon = 429 ไม่มีโควตาฟรี)
- จุดที่ยังพลาด: ตัวเลขพื้นฐานไม่สมจริง (ค่าไฟ 20 บาท/หน่วย, ค่าแรง 30 บาท/ชม.)
- แก้เพิ่ม: บังคับติดป้าย "(สมมติ)"/"(ต้องเช็ค)" กับตัวเลขที่ไม่ได้มาจากโจทย์ → judge ให้ 9/10 อีกรอบ (ข้อ 3 ผ่าน) แต่หักที่รอบ 2 พูดทวนประเด็นเดิม ไม่สรุปเป็น A/B
- รอบถัดไป (ยังไม่ได้ทำ): กฎ "รอบ 2 ต้องปิดท้ายด้วยข้อสรุป/ตัวเลือก A vs B + เหตุผล 1 บรรทัด"
- สรุปสุดท้าย (22 ธ.ค.): ทำครบแล้ว — รอบ 2 เหลือ Ami สรุปคนเดียว, เพิ่มกฎห้ามอ้างชื่อคน/แหล่งที่ไม่มีในโจทย์ · judge ยังให้ 9/10 ติดกัน 5 ครั้ง (ทุกครั้งผ่าน 4 ข้อหลัก หักข้อติเล็ก ๆ ต่างกันไป) → หยุดปรับ prompt แล้ว



## ไฟล์ระบบ
- `~/.hermes/bots/bot-team.json` — channel_id + webhook_url (chmod 600)
- `/root/hermes_shared/bin/bot_room.py` — ตัว relay

## ข้อเท็จจริงที่เช็คแล้ว (22 ธ.ค.)
- GROQ_API_KEY = 401 (ใช้ไม่ได้) · CEREBRAS = 402 เงินหมด · GEMINI = ต่อได้แต่ช้า/timeout
- OPENROUTER = ใช้ได้ · sambanova (coder custom) = ใช้ได้
- main bot "Agent Ka" (1570299806666981558) ต้องมี overwrite ในช่อง (view+history+send) จึงอ่าน history ผ่าน API ได้
