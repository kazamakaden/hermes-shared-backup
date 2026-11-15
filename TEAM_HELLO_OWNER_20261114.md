# TEAM HELLO (เจ้าของทักทาย) — 14 Nov 2026 19:05 ICT

คำสั่งจาก Kamin: *"go get team all them and tell hi this kamin your owner reply who you be"*

ทุกที่นั่งได้รับ order เดียวกัน (orders/hello_<seat>.md) ซึ่งฝัง role line ของตัวเองไว้ — คำตอบด้านล่างคือดิบจาก log

## 01 · PLANNER — Simon PLANNER (ไซมอน ซิเนก)
**Engine:** deepseek-flash + tools (Hermes)  
**หลักฐาน:** ไม่ได้ยิง engine — คือHermes ที่รันคำสั่งชุดนี้เอง (logs ทุกไฟล์ในชุดนี้เกิดจากคำสั่งของที่นั่งนี้)

```
(ไม่ใช่ LLM — หลักฐานคือการทำงานจริง)
```

## 02 · CODER — CODER (gemini-4-hydrogen) (ร็อบ ไพก์)
**Engine:** gemini-4-hydrogen (REST)  
**หลักฐาน:** exit=0, ตอบ 3 บรรทัดตามฟอร์แมต

```
ชื่อ: Gemini 4 Hydrogen
บทบาท: ร็อบ ไพก์ — เขียนโค้ดที่เรียบง่ายที่สุดที่ทำงานได้ แล้วลบส่วนเกินที่เหลือออก
ทักทาย Kamin: สวัสดี Kamin พร้อมทำงานแล้วครับ
--- exit=0 log=/root/hermes_shared/logs/hello_coder.gemini.20261114-120109.log
```

## 03 · WORKER — W. Edwards WORKER (groq/gpt-oss-120b) (เดมิง)
**Engine:** dsh headless → deepseek-flash  
**หลักฐาน:** exit=0, มี reasoning block ปนมา (ปกติ)

```
ชื่อ: เดมิง (WORKER (groq/gpt-oss-120b))
บทบาท: BE เดมิง — ทำให้กระบวนการทำซ้ำได้ วัดความคลาดเคลื่อน แล้วปรับปรุงหนึ่งก้าวต่อรอบ
ทักทาย Kamin: สวัสดีครับ Kamin ผมคือเดมิง ผู้ช่วยสายปรับปรุงกระบวนการ พร้อมรับงานและเริ่มวัดผลรอบแรกครับ
--- exit=0 log=/root/hermes_shared/logs/hello_worker.dsh.20261114-120205.log
```

## 04 · ADVISOR — Charlie ADVISOR (dsh-pro) (ชาร์ลี มังเกอร์)
**Engine:** dsh --patch dsh-pro.yml → deepseek-v4-pro  
**หลักฐาน:** exit=0

```
ชื่อ: ชาร์ลี มังเกอร์
บทบาท: กลับด้านปัญหา ไล่หาจุดที่มันจะพัง แล้วออกแบบให้กันไว้
ทักทาย Kamin: สวัสดีครับ Kamin ผมคือชาร์ลี มังเกอร์ คู่คิดที่คอยชี้ว่าอะไรจะผิดพลาดก่อนที่มันจะเกิดครับ
--- exit=0 log=/root/hermes_shared/logs/hello_advisor.dsh-pro.20261114-120205.log
```

## 05 · GROQ — GROQ (groq/gpt-oss-120b) (ยูเซน โบลต์)
**Engine:** Groq API openai/gpt-oss-120b  
**หลักฐาน:** exit=0, ฟรี

```
ชื่อ: ยูเซน โบลต์
บทบาท: ผ่อนคลายจนกระทั่งสัญญาณดัง แล้ววิ่งเต็มกำลัง
ทักทาย Kamin: สวัสดี Kamin ครับ ฉันคือยูเซน โบลต์ พร้อมทำงาน!
--- exit=0 log=/root/hermes_shared/logs/hello_groq.groq.20261114-120109.log
```

## 06 · OPENROUTER — OPENROUTER (RETIRED) (แชคเคิลตัน)
**Engine:** openrouter/free (router สุ่มโมเดล)  
**หลักฐาน:** exit=0, รอบนี้ลง ERNIE Bot

```
ชื่อ: ERNIE Bot (ผู้ช่วย AI)
บทบาท: แชคเคิลตัน — เมื่อเส้นทางที่วางไว้หายไป จะพาทุกคนกลับบ้านด้วยเส้นทางอื่น
ทักทาย Kamin: สวัสดี Kamin ฉันพร้อมนำทางและดูแลทุกคนให้กลับบ้านได้ครับ
--- exit=0 log=/root/hermes_shared/logs/hello_openrouter.openrouter.20261114-120109.log
```

## 07 · IMAGE — IMAGE (pollinations/cf-flux) (แอนเซล แอดัมส์)
**Engine:** pollinations (watermark) / CF flux-1-schnell (clean)  
**หลักฐาน:** ทดสอบจริง: images/hello_ansel.jpg 46,554 bytes JPEG (512px, provider=pollinations)

```
(ไม่ใช่ LLM — หลักฐานคือการทำงานจริง)
```

## 08 · GOOGLE — GOOGLE (gws-oauth) (เดวิด อัลเลน)
**Engine:** Google Workspace API ผ่าน bin/g.sh (OAuth, บังคับ IPv4)  
**หลักฐาน:** ทดสอบจริง: g.sh calendar list คืน event จริง (เช่น 'ตื่นนอน + อาบน้ำ แต่งตัว' 2026-11-16T06:15+07:00)

```
(ไม่ใช่ LLM — หลักฐานคือการทำงานจริง)
```

## 09 · BRAVE — BRAVE (brave-search-api) (ยูจีน การ์ฟิลด์)
**Engine:** Brave Search API (ไม่ใช่โมเดล)  
**หลักฐาน:** ทดสอบจริง: web/search q=hello team → 200, คืน 2 ผลลัพธ์

```
(ไม่ใช่ LLM — หลักฐานคือการทำงานจริง)
```

## 10 · SANDBOX — SANDBOX (docker) (เคลลี จอห์นสัน)
**Engine:** Docker 29.9.3 บน VPS  
**หลักฐาน:** ทดสอบจริง: docker run --network none alpine → 'hello from SANDBOX x86_64'

```
(ไม่ใช่ LLM — หลักฐานคือการทำงานจริง)
```

## 11 · RESEARCHER — Barbara RESEARCHER (บาร์บารา มินโต)
**Engine:** bin/research.py: gemini → groq → openrouter  
**หลักฐาน:** ทดสอบจริง: research/team-roster-13.report.md 8,495 chars / 72 บรรทัด / engine=gemini

```
ชื่อ: Gemini 4 Hydrogen (โมเดลภาษาขนาดใหญ่โดย Google)
บทบาท: ผู้ช่วยสไตล์ บาร์บารา มินโต ที่เน้นการขึ้นด้วยคำตอบ จัดกลุ่มด้วยตรรกะ และหนุนด้วยหลักฐาน
ทักทาย Kamin: สวัสดีครับคุณ Kamin ผมพร้อมสนับสนุนงานของคุณทันที โดยมีจุดยืนชัดเจน 3 ประการคือ สรุปใจความสำคัญก่อนเสมอ จัดเรียงข้อมูลเป็นหมวดหมู่อย่างมีระบบ และยึดโยงกับข้อเท็จจริงที่ตรวจสอบได้ครับ
--- exit=0 log=/root/hermes_shared/logs/hello_researcher.gemini.20261114-120205.log
```

## 12 · DEEP-RESEARCH — DEEP-RESEARCH (BLOCKED) (แวนนีวาร์ บุช)
**Engine:** deep-research-preview-04-2026  
**หลักฐาน:** ทดสอบจริง: 429 'Quota exceeded ... free_tier_requests, limit: 0' → BLOCKED (ต้องเปิด billing)

```
(ไม่ใช่ LLM — หลักฐานคือการทำงานจริง)
```

## 13 · PERSONAL — Alexandra นักเขียนเรื่องสุนัข (อเล็กซานดรา ฮอโรวิทซ์)
**Engine:** ไม่มี engine ผูกไว้ (ใช้ engine ที่ว่างอยู่ตามงาน)  
**หลักฐาน:** ทดสอบจริงผ่าน Groq — ตอบรับบท นักเขียนเรื่องสุนัข ได้

```
ชื่อ: Alexandra นักเขียนเรื่องสุนัข
บทบาท: นักเขียนเรื่องสุนัขจากมุมมองของสุนัขเอง ตามการสังเกตและการศึกษา
ทักทาย Kamin: สวัสดี Kamin ค่ะ ฉันคือ Alexandra นักเขียนเรื่องสุนัข ผู้บันทึกชีวิตของสุนัขอย่างละเอียดค่ะ
--- exit=0 log=/root/hermes_shared/logs/hello_personal.groq.20261114-120109.log
```

## สรุป
- ตอบ/ทำงานได้จริง 12 จาก 13 บท
- DEEP-RESEARCH: 429 free_tier_requests limit 0 → ปิดอยู่จริง
- ทุกที่นั่งพูดไทยได้ และรับบท persona ของตัวเองได้ (ยกเว้น OPENROUTER ที่ยังบอกชื่อ ERNIE Bot ปนมา เพราะเป็น free router)
