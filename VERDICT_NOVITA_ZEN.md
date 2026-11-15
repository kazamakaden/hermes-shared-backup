# VERDICT รอบ 3 — Novita AI + OpenCode Zen (ตรวจจากเอกสารทางการ)
**วันที่:** 14 พ.ย. 2026 · **ผู้ทำ:** Agent Ka · **หลักฐาน:** `docs.novita.ai/guides/sandbox-faq-free-tier` · `dev.opencode.ai/docs/console/models` (ดึงมาเอง ไม่ผ่านรายงานที่เพี้ยน)

---

## คำตอบสั้น (สำคัญ)

**ทั้งสองราย "ไม่ใช่ฟรีสำหรับ API แชทของเรา"** — แต่ Novita มีของฟรีที่ใช้ได้จริงในอีกทาง (sandbox คอมพิวต์)

| ราย | ฟรีจริงไหม | ต้องบัตรไหม | ใช้กับระบบเราได้ไหม |
|---|---|---|---|
| **Novita AI** | ฟรีเฉพาะ **Sandbox** (5 ตัวพร้อมกัน · 2 vCPU · 4 GiB · 1 ชม./เซสชัน) + **เครดิตโปรโมชัน $100** (ทำแบบสอบถามสั้น ๆ) | **ไม่ต้อง** | ✅ ใช้เป็น **กล่องรันโค้ดฟรี** ได้ · ❌ LLM API ยังคิดเงินต่อ token ($0.30 in / $1.20 out ต่อ 1M) |
| **OpenCode Zen** | มีโมเดลฟรี 15+ ตัว **แต่เอกสารระบุ "Free-tier chat models require OpenCode"** | ต้อง login + **ใส่ข้อมูลจ่ายเงิน/เครดิต** เพื่อเอา API key | ❌ เรียกจาก `handoff.sh` ไม่ได้ — โมเดลฟรีผูกกับตัว OpenCode client เท่านั้น |

## ข้อความดิบจากเอกสาร (อ้างตรง)
**Novita:**
> "Every new account starts on the **Free tier**, which allows up to 5 concurrent sandboxes of up to 2 vCPU and 4 GiB each. New users can also claim **$100 in promotional credits** by completing a short account setup survey — **no credit card required**."
> "Promotional credits are applied to **eligible sandbox usage** first… When credits are used up or expire, usage continues pay-as-you-go at the standard rates."

**OpenCode Zen:**
> "Sign in to the console, **add your billing details and credits**, and copy your API key."
> "**Free-tier chat models require OpenCode**" (คือต้องใช้ผ่านตัว client ไม่ใช่ raw API)

## ผลต่อการตัดสินใจของ Kamin
1. **อย่าจ้าง OpenCode Zen** — ไม่ผ่านเกณฑ์ "เรียกใช้ได้จากระบบเราแบบฟรี" (ต้องมี OpenCode client + ข้อมูลจ่ายเงิน)
2. **Novita = จ้างแบบจำกัดบทบาท** — ใช้ **sandbox ฟรี** เป็นที่รันเทสต์/sคริปต์ (แทน Docker บน VPS ที่กินดิสก์) แต่ **ไม่ใช้เป็น engine ภาษา** เพราะคิดเงินต่อ token เท่าราคา DeepSeek
3. กฎ "ฟรีหรือถูกที่สุด" ของพี่ → Novita ผ่านเฉพาะด้าน compute, ไม่ผ่านด้าน LLM

## แผนทดสอบถ้าพี่ยืนยัน (ต้องใช้คีย์)
**ต้องเตรียม:** สมัคร novita.ai (ฟรี ไม่ใช้บัตร) → Key Management → คีย์ 1 ตัว
**ทดสอบ 2 ข้อ (10 นาที, ใช้เครดิต promotional):**
1. **ทดสอบ LLM:** ยิง 3 เคสเดียวกับที่ทดสอบ Cloudflare (impl-spec / JSON / rules) ดูว่าคุณภาพเท่า groq/cf ไหม
2. **ทดสอบ Sandbox:** รัน `check_output.py` ใน Novita sandbox → ถ้าผ่าน = เราได้กล่องรันโค้ดฟรี ลด load Docker บน VPS

**ถ้าไม่ทดสอบ:** ระบบยังเดินได้ด้วย 6 engine ที่มี (groq / cf / gemini / dsh / dsh-pro / openrouter)

## สิ่งที่ยังไม่ยืนยัน
- เครดิต $100 ใช้กับ **LLM inference** ได้หรือไม่ (เอกสารเขียนว่าใช้กับ "eligible sandbox usage" เท่านั้น) — ต้องทดสอบด้วยคีย์จริง
- OpenCode Zen โมเดลฟรี ใช้ผ่าน endpoint ตรงได้จริงหรือไม่ในทางปฏิบัติ (เอกสารบอกว่าต้องใช้ OpenCode)
- ยังไม่ได้ตรวจรายการใน digest รอบ 3 ที่เหลือ (adtestbench/anchorterminal เป็นแหล่งทุติยภูมิ)
