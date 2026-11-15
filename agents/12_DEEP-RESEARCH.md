# 12 · DEEP-RESEARCH — linkup/research (TRIAL) ← tavily (สำรอง)

**ทะเบียน:** 12 / 13 · **อัปเดต:** 14 Nov 2026 19:05 ICT · **เจ้าของ:** Kamin · **ผู้ตรวจ:** Agent Ka (PLANNER)

| หัวข้อ | ข้อมูล |
|---|---|
| ที่นั่ง | DEEP-RESEARCH |
| โมเดลที่ผูก | BLOCKED |
| หน้าที่ | วิจัยเชิงลึกอัตโนมัติของ Google — ยังใช้ไม่ได้ |
| Engine / Model | deep-research-preview-04-2026 |
| บท (role line) | `role = Deep-Research (BLOCKED) — สร้างเส้นทางเชื่อมระหว่างเอกสาร เพราะตัวการเชื่อมโยงนั่นแหละคือความรู้` |
| สถานะทดสอบ | ทดสอบจริง: 429 'Quota exceeded ... free_tier_requests, limit: 0' → BLOCKED (ต้องเปิด billing) |

## คำตอบเมื่อ Kamin ทักทาย (ดิบ ไม่แก้ไข)

```
(ที่นั่งนี้ไม่ใช่ LLM — ทักทายด้วยการทำงานจริง ดูหลักฐานด้านล่าง)
```

## กติกาของที่นั่งนี้
- พูดไทย สุภาพ ลงท้าย ครับ/ค่ะ เรียกผู้ใช้ว่า พี่ หรือ Kamin
- ห้ามแต่งข้อมูล ตัวเลข หรือคำพูดที่ไม่มีแหล่ง
- ทำงานตาม order เท่านั้น ไม่ขยายขอบเขตเอง

---
อ้างอิงบทเต็ม: `/root/hermes_shared/personas/12_DEEP-RESEARCH*.md` · log: `/root/hermes_shared/logs/`

---
## สถานะใหม่ 15 พ.ย. 2026 (HR)
- เดิม: ❌ BLOCKED (Gemini deep-research free tier limit 0)
- ใหม่: **TRIAL → HIRED (ตามผลวัด)**: Exa deep (5-16s, 10 แหล่ง, $0.012/query) · สำรอง Linkup search (4,000 ฟรี, 25-31s) · สำรอง 2 Tavily search (0.3s) · **Jina ปลดถาวร** (115.5s + 171,502 tokens/query + CC-BY-NC ห้ามใช้เชิงพาณิชย์)
- adapter: `bin/deep_research.py --provider linkup --query "..."` (dry-run ผ่านแล้ว, รอ `LINKUP_API_KEY`)
- เกณฑ์ผ่านงาน: ≤60s · ≥3 citations · `critic_run` PASS · ไม่ผ่าน = สลับ Tavily
- canon: `HR/DEEP_RESEARCH_CANDIDATES.md`
- ชั้นค้นเว็บที่ใช้ได้: Serper (0.8s) · Firecrawl (1.8s) · Tavily (0.3s) — **Bright Data ปลด** (ไม่มี zone)
- **จ้างใหม่ 15 พ.ย. (ฟรี ไม่ต้องมีคีย์): Parallel MCP** 0.8-0.9s · 10 แหล่ง · **Exa MCP** 0.4s · 6 แหล่ง
- **ปลด 15 พ.ย. (ตัดความเสี่ยงเงิน): Linkup + You.com** → เหลือ Parallel MCP → Exa MCP → Exa deep-lite
- **You.com Research (ปลดแล้ว)** — 10.3-16.3s · 6-10 แหล่ง · 100 search/วัน + credit $100
- **ปลดรอบ 3**: Parallel (101s/3 แหล่ง) · Valyu (156.8s) · Zhipu (คีย์ 401) · Mistral (จ่ายเงิน)
- **GPT Researcher ปลด 15 พ.ย.** — self-host รันไม่จบ (langchain-google-genai คืน list → TypeError ที่ choose_agent), ดูแลเองเกินคุ้ม
