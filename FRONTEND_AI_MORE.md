# AI สำหรับงาน front-end / website — ตัวเลือกเพิ่มเติม (15 พ.ย. 2026)

## 1) เครื่องมือสร้างเว็บทั้งหน้า (prompt → เว็บ)
| เครื่องมือ | จุดแข็ง | ราคา | ฟรี? |
|---|---|---|---|
| **v0 (Vercel)** | React/Tailwind สวยที่สุด · deploy 1 คลิก | $30/คน/เดือน | ✅ มีแผนฟรี |
| **Lovable** | prototype เร็ว แก้ผ่านแชต | $25/เดือน (5 credits/วัน) | ✅ |
| **Bolt** | ยืดหยุ่น แก้โค้ดเองได้ | ~$20/เดือน | ✅ |
| **Relume** | brief → sitemap → wireframe → เว็บ พร้อม export Figma/Webflow/React | Pro (มีแผนฟรี) | ✅ |
| **Framer** | ดีไซน์ + publish เว็บจริง + CMS | รายเดือน | ✅ มีฟรี |
| **Base44 / B12** | internal tools / ฟอร์มธุรกิจ | ~$20–40 | ✅ |
| **Kite** | agent ตรวจ typos/alt text ก่อน publish | มีแผนฟรี | ✅ |

## 2) แปลงดีไซน์ → โค้ด (design-to-code)
| เครื่องมือ | รับอะไร | ออกอะไร | ราคา |
|---|---|---|---|
| **Figma Make** | Figma file | code/hosted app | รวมใน Figma Full seat |
| **Anima** | Figma | React/Vue/HTML | ฟรี 5 ครั้ง/วัน · ~$20/seat |
| **Locofy** | Figma | React/Next/HTML | มีฟรี |
| **Builder.io Visual Copilot** | Figma/ภาพ | component เข้า repo | ฟรี · $19+/user |
| **screenshot-to-code** (โอเพนซอร์ส) | ภาพหน้าจอ | HTML/React | ฟรี 100% |

## 3) ชุดคอมโพเนนต์ (ประหยัดที่สุด — ใช้ฟรี)
| ของ | ให้อะไร | ราคา |
|---|---|---|
| **shadcn/ui** | คอมโพเนนต์ accessible พร้อมใช้ + AI-friendly | ฟรี โอเพนซอร์ส |
| **shadcn.io/ai** | 45 คอมโพเนนต์แชต AI (React/Vue/Svelte/Solid) | ฟรี |
| **Shadcn Studio** | blocks/templates + theme generator | ฟรีบางส่วน / Pro |

## 4) โมเดลที่เก่ง front-end (ใช้ผ่าน API)
| โมเดล | Coding index | ราคา output/1M | หมายเหตุ |
|---|---|---|---|
| Claude Opus 5.5 | สูงสุดกลุ่ม | $20 | WebDev Arena 1,814 |
| Claude Sonnet 5.5 | 48.6 | $10 | คุ้มกว่า Opus |
| **Claude Haiku 5.5** | 90.4% Vibe Code Bench | — | **ต้นทุน $0.20/งาน — คุ้มสุด** |
| **Gemini 4 Hydrogen** | **77.9** | $7.50 | **อยู่ในมือเราแล้ว (ฟรี tier)** |
| Kimi K3 | 61.4 (แต่ชนะ Design Arena 1336 vs 1320) | $15 | งานดีไซน์สวย |
| **DeepSeek V4.1 Flash** | กลาง | $0.60 | **ถูกสุด $0.15/$0.60 — เราใช้อยู่** |

## 5) แนวทางที่แนะนำสำหรับเรา (เรียงตามต้นทุน)
**A. ฟรี/ถูกสุด (ทำได้เลยวันนี้)**
`shadcn/ui + shadcn.io/ai` เป็นฐาน → ให้ deepseek เขียน glue logic → QA ด้วย vision loop ของเรา
- ต้นทุน ~$0.002/หน้า · ได้ UI ที่ accessible และสวยตามมาตรฐาน shadcn

**B. คุ้มสุดถ้าจ่ายเงิน**
Claude **Haiku 5.5** ($0.20/งาน, 90.4% ของ Fable) สำหรับหน้าสำคัญ

**C. เร็วสุด ไม่ต้องเขียนโค้ด**
v0 (ฟรี) หรือ Relume → export React แล้วเอาเข้า pipeline เราเพื่อตรวจ/แก้

**D. งานลูกค้าระดับพรีเมียม**
Sonnet 5.5 ($4/งาน, 92.4%) หรือ Fable 5.2 ($16/งาน, 93.8%)
