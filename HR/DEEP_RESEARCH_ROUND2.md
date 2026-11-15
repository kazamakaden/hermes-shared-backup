# HR ROUND 2 — ขยาย DEEP-RESEARCH (15 พ.ย. 2026)
**กติกาเดิม 3 ข้อ:** (1) ต้องดีขึ้นไม่ฉุดลง (2) ต้องเร็ว ≤60s (3) ต้องถูก/ฟรีจริง

## ผู้สมัครรอบ 2 (ทดสอบ endpoint จริง)
| ผู้สมัคร | ประเภท | โควตาฟรี | endpoint | ผลคัด |
|---|---|---|---|---|
| **Valyu DeepResearch** | deep research API จริง | 2,000 credits/เดือน (อีเมลงาน) · fast mode 25 credits/task ≈ 80 งาน/เดือน | `/v1/deepresearch` → 403 (ต้องคีย์) | **จ้าง (ทดลอง)** |
| **GPT Researcher (self-host)** | deep research ที่เรารันเอง | ฟรี (ใช้ groq/gemini ของเรา ไม่มีโควตาเพิ่ม) | ยังไม่ติดตั้ง | **ทดลองหลังติดตั้ง** |
| Parallel | deep research API | $5 credit/เดือน แต่ **ต้องผูกบัตร** | `/v1/tasks` → 401 | ไม่รับ (ผิดกติกา 3: ต้องใช้บัตร) |
| Serper | search API (ไม่ใช่ deep) | 2,500 query (ครั้งเดียว) | 403 | เครื่องมือค้นเว็บ ไม่ใช่ deep research |
| Bright Data SERP | search API | 5,000 credits/เดือน | timeout 12s จาก container | เครื่องมือค้นเว็บ |
| Firecrawl | crawl/search | 1,000 credits/เดือน (500 search) | 500 (ต้องคีย์) | เครื่องมือช่วยอ่านหน้าเว็บ |
| Perplexity / You.com | deep research | ไม่มีฟรี | — | ไม่รับ |

## คำตัดสิน
- **จ้าง: Valyu DeepResearch** = สำรอง 3 (deep research API จริง, 2,000 credits/เดือน ฟรี, ~80 งาน)
  - เงื่อนไข: ต้องสมัครด้วยอีเมลงาน (อีเมลส่วนตัวได้ 1,000 credits) และต้องทดสอบเวลาจริงก่อนขึ้นเป็นสำรอง 1
- **ทดลอง: GPT Researcher (self-host)** = สายทำเองทั้งหมด ฟรี ไม่มีเพดานโควตา แต่ต้องติดตั้งบน host (pip) และใช้ groq เป็นสมอง → ถ้าเร็ว ≤60s จะกลายเป็นตัวหลักต้นทุน 0
- **ไม่รับ: Parallel** (ต้องผูกบัตร) · **ไม่นับ: Serper/Bright Data/Firecrawl** (เป็นเครื่องมือค้นเว็บ ไม่ใช่ deep research — เก็บไว้ใช้เป็นชั้นค้นข้อมูลของ GPT Researcher ได้)

## ลำดับชั้นปัจจุบัน (หลังรอบ 2)
1. Exa deep — 3.4–15.8s · 10 แหล่ง · $0.012/query (ทำงานจริงแล้ว end-to-end)
2. Linkup search deep — 24.9–30.8s · 9–12 แหล่ง · ฟรี 4,000 query
3. Valyu DeepResearch — รอคีย์ (คาด ~80 งาน/เดือน ฟรี)
4. Tavily search — 0.3s คำตอบสั้น
5. GPT Researcher self-host — รอติดตั้ง
- ปลด: Jina (CC-BY-NC + 115.5s) · Gemini Deep Research (ไม่มีฟรี API) · OpenAI o3-deep-research (จ่าย)

## สิ่งที่ต้องทำต่อ (ไม่ต้องรอ Kamin)
- เขียน adapter Valyu ทันทีที่ได้ schema (`docs.valyu.ai`)
- ลองติดตั้ง GPT Researcher บน host แล้ววัด 3 คำถามเทียบ Exa ด้วยเกณฑ์เดิม
