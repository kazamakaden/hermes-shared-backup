# FRONTEND — หลักการออกแบบที่ "ดูเป็นคน" และ "ระดับลักชัวรี"
_อัปเดต 16 พ.ย. 2026 · ทีมวิจัย: RESEARCHER (groq) · ตรวจ/แก้โดย Agent Ka · ใช้กับ shadcn/ui_

## 1) หลัก 6 ข้อ (มีหลักฐานรองรับทุกข้อ)
1. **เทคโนโลยีเป็นฉากหลัง ไม่ใช่พระเอก** — ลูกค้าลักชัวรีต้องรู้สึกว่า "เลือกเองได้" ไม่ใช่ถูกบังคับด้วยระบบ; ไอพีซอสระบุตรง ๆ ว่าเทคโนโลยีต้องอยู่เบื้องหลัง และเพิ่มการสื่อสารคน-to-คนในเบื้องหน้า (Ipsos, มี.ค. 2026)
   → ทำใน UI: ไม่มี pop-up เด้งเอง, ไม่ autoplay, ให้ผู้ใช้กดเปิดเองทุกครั้ง
2. **Human layer ต้องมีป้ายว่าเป็นคน** — McKinsey (2026): จุดที่ทำให้ต่างคือ judgment / reassurance / discretion ของคน; AI ช่วยให้ชั้นนี้ scale ได้ แต่ไม่แทน
   → ทำใน UI: แสดงว่าข้อความไหนมาจากคน (ชื่อ/รูปผู้ตอบ) และมีช่องทางคุยกับคนจริงเสมอ
3. **Trust by design** — สวิตช์ไม่ระบุตัวตน, ประมวลผลบนเครื่อง, หน้าตั้งค่าการใช้ข้อมูล (McKinsey 2026)
4. **พื้นที่ว่างคือตัวสร้างความหรู** — การทดลองกับผู้เข้าร่วม 118 คน: เว็บที่พื้นที่ว่างเด่น ทำให้ perceived luxuriousness สูงขึ้นผ่าน classical aesthetics (Springer, บทที่ 10.1007/978-3-658-43936-1_12)
   → ทำใน UI: section padding แนวตั้ง ≥ 96px บนเดสก์ท็อป, ความยาวบรรทัด 60–75 ตัวอักษร
5. **Quiet luxury** — เส้นสะอาด typography คุณภาพสูง animation **ละเอียดอ่อน** ไม่ใช่เน้น (bkthemes, 2026)
   → ทำใน UI: ใช้สี 2 โทน + 1 accent, ไม่ใช้เงาหนัก, ไม่ใช้ gradient หลายสี
6. **ลักชัวรีคือความนิ่ง ไม่ใช่ความเร็ว** — 84% ของผู้บริโภคลักชัวรีต้องการ "ชิ้นงานที่ไม่มีวันตกยุค" (Ipsos 2026)
   → ทำใน UI: ลดจำนวน animation ต่อหน้า (≤ 2 อย่างที่ขยับตลอด), ที่เหลือขยับเฉพาะตอน hover/focus

## 2) โครงหน้าที่แนะนำ (ใช้ชิ้นส่วน shadcn/ui ที่มีอยู่)
- **Navbar**: โปร่งใสตอนบน → เบลอพื้นหลังเมื่อ scroll (`backdrop-blur` + `border-b`), ความสูงคงที่
- **Hero**: ข้อความซ้าย / ภาพขวา, ไม่มี carousel อัตโนมัติ, ปุ่มหลัก 1 ปุ่ม + ลิงก์รอง 1 อัน
- **Section**: `container` เดียว, ระยะห่างแนวตั้งสม่ำเสมอ (96 / 128 / 160 px ตามลำดับความสำคัญ)
- **Card**: `rounded-xl border border-neutral-200/60` + เงานุ่ม 1 ชั้น, hover ยกขึ้น 2px + เงาเพิ่มเล็กน้อย
- **CTA**: ปุ่มเดียวต่อโซน; ปุ่มรองเป็น ghost ไม่ใช่สีเต็ม
- **Typography**: ตัวเนื้อ 16–18px, line-height 1.6; ตัวheading ใช้ 2 น้ำหนักเท่านั้น (500/600)

## 3) ที่ห้ามทำ (ทำให้ดู "ไม่ใช่คน" ทันที)
- ข้อความขายเกินจริง ("ที่สุดในโลก", "เปลี่ยนชีวิตคุณ")
- animation ที่เล่นซ้ำไม่หยุดในที่ที่ไม่มีข้อมูลเปลี่ยน (infinite loop)
- ภาพสต็อกที่คนเห็นแล้วรู้ว่าเป็นสต็อก; ถ้าไม่มีภาพจริง ใช้พื้นที่ว่าง + typography แทน
- ฟอร์มยาวติดกันโดยไม่แบ่งขั้น; ใช้ 1 หน้าจอ = 1 คำถาม
- auto-carousel ที่เลื่อนเอง, pop-up เก็บอีเมลทันทีที่เข้าหน้า

## 4) การวัดว่า "human/luxury" ได้จริง (ไม่ใช่ความรู้สึก)
| ตัวชี้วัด | เก็บอย่างไร | เป้าเริ่มต้น |
|---|---|---|
| เวลาถึง CTA แรก (first interaction) | event ใน analytics | ≤ 8 วินาที |
| อัตรากรอกฟอร์มครบ | form_start → form_submit | ≥ 40% |
| อัตราปิด pop-up ทันที | event close < 2 วินาที | ≤ 30% |
| จำนวน animation ที่เล่นเองต่อหน้า | นับในโค้ด | ≤ 2 |
| คะแนน CLS (หน้าต้องไม่กระโดด) | Lighthouse | ≤ 0.1 |

## 5) แหล่งอ้างอิง
- Ipsos, _Hedonism, Heritage and Human-Centricity_ (มี.ค. 2026) — https://www.ipsos.com/sites/default/files/ct/publication/documents/2026-03/hedonism-heritage-human-centricity.pdf
- McKinsey, _When AI meets desire_ (2026) — https://www.mckinsey.com/industries/retail/our-insights/when-ai-meets-desire-innovating-human-centered-luxury-experiences-in-the-agentic-age
- Springer, _Perceived Aesthetics and Informativeness of Luxury Fashion Websites_ — https://link.springer.com/chapter/10.1007/978-3-658-43936-1_12
- bkthemes, _Current Design Trends and Best Practices_ (2026) — https://bkthemes.design/blog/current-design-trends-and-best-practices
- shadcn/ui CLI docs — https://ui.shadcn.com/docs/cli

## 6) หมายเหตุจาก Agent Ka
รายงานดิบของทีม (`research/frontend-human-luxury.report.md`) มี **คำสั่งติดตั้งที่แต่งขึ้นเอง 3 จุด** (`lucide-animated/icons`, `microkit-ui/components`, `wensity/text-motion`) — ไฟล์นี้แก้ให้ใช้เฉพาะรูปแบบที่ตรวจจากเอกสารจริงแล้ว ดู `guides/FRONTEND_MOTION_ICONS.md` ข้อ 3
