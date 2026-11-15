# HF FINDING — Hugging Face Inference Providers: ฟรีจริงหรือไม่ (ขุดจากเอกสารทางการ)
**วันที่:** 14 พ.ย. 2026 · **ผู้ทำ:** Agent Ka · **หลักฐาน:** เอกสารทางการ `huggingface.co/docs/inference-providers/pricing` (ดึงมา 6,257 ตัวอักษร) + `docs/hub/billing` + `huggingface.co/subscribe/pro`

---

## คำตอบ: **ไม่ฟรี** — และหลักฐานอยู่ที่เดียวกับที่ Kamin คิดไว้

**ข้อความดิบจากหน้าของ Hugging Face (คัดมาตรง ๆ):**

> "PRO users and Team or Enterprise organizations receive monthly credits to use with Inference Providers. **Free users can use Inference Providers by purchasing credits**, or by upgrading to PRO"

| ระดับบัญชี | เครดิตฟรี/เดือน | ใช้ Inference Providers ได้อย่างไร |
|---|---|---|
| **Free** | **None (ไม่มี)** | ต้อง **ซื้อเครดิต** ก่อน |
| **PRO** | **$2.00 / เดือน** | ใช้เครดิตได้ทันที (ต้องจ่ายค่า PRO) |
| Team / Enterprise | $2.00 ต่อที่นั่ง/เดือน | ใช้เครดิตได้ (แชร์ทั้งองค์กร) |

**เครดิตคืออะไร:** "general-purpose **compute credits**" ใช้ได้กับ Inference Providers, Inference Endpoints, Spaces (รวม ZeroGPU) และ Jobs · ให้ทุกเดือน และถูกใช้ก่อนคิดเงินแบบ pay-as-you-go

**ราคา PRO:** หน้า pricing ของ HF ไม่ระบุราคา PRO — แหล่งบุคคลที่สามระบุ **$9/เดือน**

## ข้อขัดแย้งที่ต้องบอก
- บทความบล็อกหนึ่งอ้างว่า **บัญชีฟรีได้ $0.10/เดือน** — **ขัดกับหน้าทางการ** ที่บอกว่า Free = None
- ผมยึด **เอกสารทางการ** เป็นหลัก ⇒ **บัญชีฟรี = $0**

## คำตัดสิน HR: ❌ ไม่จ้าง
1. **ไม่ฟรีจริง** — เครดิตฟรี 0 บาท ต้องซื้อก่อน
2. ถ้าจะใช้เครดิต $2/เดือน ต้องจ่าย PRO **$9/เดือน** = จ่าย $9 ได้ $2 → **ขาดทุน 4.5 เท่า**
3. เทียบของที่เรามีอยู่ (ฟรีจริง ไม่ต้องบัตร): groq 1,000 RPD · Cloudflare 10k neurons/วัน · Gemini 20/วัน · Z.ai 15 req/min (รอคีย์)
4. **storage** ไม่ใช่ประเด็น (API) — ประเด็นคือ **ไม่มีของฟรีให้ใช้**

**ถ้าพี่อยากใช้ HF จริง** ทางเดียวที่คุ้มคือ **ซื้อเครดิตแบบครั้งเดียว** แล้วยิงผ่าน provider ที่ถูกสุด (HF route ไป Fal.ai, Fireworks, Groq, OpenRouter, Together, Replicate) — แต่ก็ยังแพ้ของฟรีที่เรามี

## ข้อจำกัดของรอบนี้ (ต้องบอกตรง ๆ)
- รายงานที่ RESEARCHER เขียนรอบนี้ใช้ **engine=openrouter** (เพราะ gemini ติดโควตาและ groq ล้ม) และมี **ข้อความต่างประเทศหลุด** (เช่น "že účet zdarma dostane kredit", "nepravda") → **คุณภาพใช้ไม่ได้**
- ข้อสรุปในเอกสารนี้จึงอ้างจาก **ข้อความต้นฉบับที่ผมดึงมาเอง** ไม่ได้อ้างรายงานนั้น
- ยังไม่ได้ทดสอบว่า HF คิดเงินจริงอย่างไรเมื่อเครดิตหมด (ไม่ทดลองเพราะต้องใช้บัตร)
