# ENGINE MATRIX — ผลทดสอบ 3 เคสของ engine ฟรี (14 พ.ย. 2026)
**ผู้ทำ:** Agent Ka · **เกณฑ์:** grader เดียวกับ Level 11–40 (ตัดเกรดด้วยโค้ด) · ค่าใช้จ่าย $0

---

## ผลทดสอบ (14 คะแนนเต็ม)

| Engine | impl-spec (เขียนโค้ด) | JSON extract | rules-stack (กฎซ้อน) | รวม |
|---|---|---|---|---|
| **groq gpt-oss-120b** | 3/3 | 5/5 | 6/6 | **14/14 (100%)** |
| **cf Llama 3.3 70B** | 3/3 | **0/5** | 3/6 | 9/14 (64%) |
| **zai GLM-4.5-Flash*** | **0/3** | 5/5 | 4/6 | 9/14 (64%) |
| **cer gpt-oss-120b** | 3/3 | 5/5 | **1/6** | 9/14 (64%) |

\* Z.ai: `glm-4.7-flash` ตอบ `1305 service overloaded` ทุกครั้งที่ทดสอบ → ระบบ fallback ไป `glm-4.5-flash` อัตโนมัติ **ผลนี้จึงเป็นของ 4.5 ไม่ใช่ 4.7** ต้องทดสอบ 4.7 ซ้ำเมื่อเซิร์ฟเวอร์ว่าง

## สิ่งที่ค้นพบ: แต่ละตัวเก่งคนละอย่าง (ไม่ใช่ "ตัวไหนดีสุด")

- **groq** — ครบทุกด้าน (ใช้เป็นตัวหลักของงาน JSON/ตรวจ)
- **cf** — **เขียนโค้ดได้** แต่ JSON ไม่ผ่านเลย → ห้ามใช้กับงาน JSON
- **cer (Cerebras)** — **เขียนโค้ด + JSON ได้** แต่ทำตามกฎหลายข้อพร้อมกันแย่มาก (1/6)
- **zai** — **JSON ดี** แต่เขียนโค้ดตามสเปกไม่ผ่าน (ด้วย 4.5) และกฎซ้อนกลาง ๆ

⇒ **สรุปการจ้าง:** ไม่มีตัวไหนแทน groq ได้ แต่ cf/cer/zai **ต่อกันเป็นตาข่ายสำรอง** ได้ — ถ้า groq ล่ม ยังมีตัวที่ทำงานแต่ละประเภทได้

## ตารางเส้นทางงาน (routing ที่ควรใช้)

| งาน | engine ที่ควรใช้ | ห้ามใช้ |
|---|---|---|
| JSON / สกัดข้อมูล | **groq → zai → cer** | cf |
| เขียนโค้ดตามสเปก | **groq → cf → cer** | zai (4.5) |
| ทำตามกฎหลายข้อ/ฟอร์แมตเข้ม | **groq → dsh** | cer / cf |
| งานคิดยาก/ตัดสิน | **dsh-pro** | ตัวฟรีทั้งหมด |
| สำรองงานสั้น | openrouter | งานยาว |

## สถานะคีย์ (ไม่แสดงค่า)
`DEEPSEEK` · `GEMINI` · `GROQ` · `OPENROUTER` · `CF_ACCOUNT_ID`+`CF_API_TOKEN` · `ZAI` · `CEREBRAS` · `BRAVE`
**หมายเหตุความปลอดภัย:** คีย์ที่พี่พิมพ์ในแชทถูกบันทึกในประวัติแชทแล้ว — ควรหมุนคีย์ Z.ai และ Cerebras ใหม่เมื่อสะดวก (ผมใช้ได้ตามปกติ ไม่ต้องรีบ แต่บอกไว้ครั้งเดียว)

## Mistral — ตรวจแล้ว **ไม่ฟรีอีกต่อไป**
> "Since about **2026-11-05**, Mistral's Free plan covers Vibe and Studio and **does not include API access** … creating API keys and calling the API require **billing activation and pay-as-you-go**"
> "Before then, Free mode let anyone create API keys with no credit card. The pricing page listed **$10/month API credits** on Free plan until 2026-10-07."
⇒ **อย่าสมัคร** — ไม่ผ่านเกณฑ์ "ฟรี" อีกแล้ว (ข้อมูลนี้ต่างจากรายงานรอบแรกของผมที่บอกว่าฟรี)

## Z.ai — ทดสอบซ้ำ glm-4.7-flash (15:xx ICT)
| Model | impl-spec | JSON | rules | รวม |
|---|---|---|---|---|
| **glm-4.7-flash** | 0/3 (ตอบว่าง) | 0/5 (ว่าง) | 0/6 (ว่าง) | **0/14** |
| glm-4.5-flash | 0/3 | 5/5 | 4/6 | 9/14 (64%) |

**คำสั่ง Kamin (15:xx): ปลด `glm-4.7-flash` ออกจากระบบแล้ว** (fired) — คืนคำตอบว่างทุกครั้ง (overload) · ใช้ **`glm-4.5-flash` เป็นตัวเดียว** ของที่นั่ง zai (JSON ดี / โค้ดอ่อน)
⇒ เก็บ zai เป็น **ตัวสำรองงาน JSON** ไปก่อน และตั้ง `ZAI_MODEL=glm-4.5-flash` เป็นค่าเริ่มต้น

## Ollama / โมเดลรันเอง — ตอบว่า **ใช้ไม่ได้บนเครื่องนี้** (วัดฮาร์ดแวร์จริง)
| ทรัพยากร | ค่าที่วัดได้ | เพียงพอไหม |
|---|---|---|
| CPU | **1 คอร์** | ❌ inference จะช้ามาก |
| RAM | **1 GB total** | ❌ โมเดลเล็กสุด (qwen3:1.7b) ใช้ 1.4 GB |
| ดิสก์ว่าง | 16 GB | ⚠️ พอเก็บ แต่ไม่พอรัน |
| GPU | **ไม่มี** | ❌ ต้องรันบน CPU |
| Ollama | ยังไม่ติดตั้ง | — |

⇒ **ไม่แนะนำให้ติดตั้ง Ollama** — RAM 1GB ต่ำกว่าขนาดโมเดลที่เล็กที่สุด และ 1 คอร์จะตอบช้าหลายนาที/คำถาม
ทางที่เหมาะคือ **ใช้ API ฟรีต่อ** (groq / cf / zai / cer / gemini) ซึ่งเร็วกว่าและไม่กินเครื่อง

## Novita AI — "sandbox" หมายถึงอะไร
- **sandbox** = กล่อง Linux ชั่วคราวที่เขารันให้เรา (2 vCPU, 4 GiB, 1 ชั่วโมง/เซสชัน, 5 กล่องพร้อมกัน) ใช้ **รันโค้ด/เทสต์** ไม่ใช่ตัวตอบคำถาม
- **เครดิต $100** (ทำแบบสอบถาม ไม่ใช้บัตร) ใช้กับ **sandbox/compute** ตามเอกสาร
- **LLM API ของ Novita** (ตัวตอบคำถาม) **ยังคิดเงิน** $0.30 in / $1.20 out ต่อ 1M = เท่า DeepSeek
⇒ ถ้าพี่จะเอา เราได้ **ที่รันเทสต์ฟรี** ไม่ได้ "สมองเพิ่ม" — ผมยังไม่แนะนำให้เสียเวลาสมัคร เว้นแต่ Docker บน VPS จะตัน

## อัปเดต 17 พ.ย. 2026 (Agent Ka) — chain ของ TEAM RESEARCH เปลี่ยน
- `bin/research.py` ENGINES = **gemini → groq → cer → cf → deepseek**
  - เพิ่ม `cer` (cerebras_engine.py) และ `cf` (cf_engine.py) เป็น fallback ฟรี
  - ทดสอบจริง: ตัด gemini/groq/deepseek → `engine=cer` 2.1s · ตัดเพิ่ม cer → `engine=cf` 13.6s · critic PASS ทั้งคู่
- `deepseek` ถูกตั้ง `PERMANENT` ใน `growth/quota/dead.txt` (ตามกฎใช้ฟรีเท่านั้น)
- `dead.txt` ลงวันที่ = หมดอายุเองเที่ยงคืน ICT · ใช้ `quota_guard.py dead <engine> <reason> [--permanent]` ห้ามแก้มือ
- งานขนานให้ใช้ `bin/team_parallel.sh <topics.txt> 2` (คิวสูงสุด 2 · 5 งานพร้อมกันเดิมทำ groq ชน TPM)
