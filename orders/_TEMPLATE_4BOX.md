# ORDER: <slug>
ORDER: <slug>
TYPE: short
TO: dsh
ROLE: planner
WHY: <1 บรรทัด ทำไมต้องทำ>
JOB: <งานเดียว วัดได้ ≤50 ตัวอักษร>
INPUT: /shared/out/CONTEXT_4BOX_AGENTKA.md + <ไฟล์/STATE ล่าสุด>
FACTS: <ความจริงหน้างาน 3 ข้อ ที่ต้องใช้>
DONE: <ผลลัพธ์ที่วัดได้ ≤50 ตัวอักษร>
FORMAT: ไฟล์ .md ≤60 บรรทัด → /shared/out/<slug>.md
CAP: 1 รอบ · ห้ามเกิน 60 บรรทัด · ห้ามแต่งเลข
REPORT: ทำอะไร/ได้อะไร/ติดอะไร/ต่อ (4 บรรทัด)

## กฎจากกล่อง 3 (แนบทุกครั้ง)
- ห้ามแต่งตัวเลข/แหล่งอ้าง · ห้าม superlative · ต้องผ่าน check_output.py
- จบงาน: เขียน /shared/out/<slug>_STATE.md + python3 bin/queue.py done <id> --min N
