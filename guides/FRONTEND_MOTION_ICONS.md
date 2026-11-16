# FRONTEND — Motion, hover และไอคอนที่มี animation (บน shadcn/ui)
_อัปเดต 16 พ.ย. 2026 · ตรวจโดย Agent Ka · ทุกคำสั่งติดตั้งด้านล่างตรวจจากเอกสารทางการแล้ว_

## 1) กติกาเหล็ก 4 ข้อ
1. **ทุก hover/focus ต้องมี transition** — ไม่มีข้อยกเว้น (ปุ่ม, ลิงก์, การ์ด, ไอคอน) · ไอคอนที่สื่อการกระทำต้องขยับตอน hover/press (download, send, bell, chevron)
3. **ห้ามให้ animation เป็นช่องทางเดียว** ในการบอกสถานะ — ต้องมีข้อความ/ไอคอน/`aria-live` กำกับ
4. **ทุก animation ต้องมีคู่ `prefers-reduced-motion: reduce`** ที่ยุบเหลือ opacity

## 2) ตารางเวลา (ใช้ตัวเลขชุดนี้เท่านั้น อย่าคิดเอง)
| การกระทำ | เวลา | Easing | ที่มา |
|---|---|---|---|
| press / toggle | 100–150 ms | ease-out | NN/g 2020 · uxmagic 2026 |
| hover (ปุ่ม/การ์ด/ไอคอน) | 150–200 ms (กลาง 150) | ease-out | NN/g 2020 · uxmagic 2026 |
| dropdown / modal / sheet | 200–300 ms | cubic-bezier(0.4, 0, 0.2, 1) | uxmagic 2026 |
| fade/slide ทั่วไป | 150–250 ms | ease-out เข้า / ease-in ออก | hallmark reference |
| entrance / reveal | 200–400 ms | ease-out | hallmark reference |
| งานฉลอง (ใช้น้อย) | 400–1000 ms | ease-out | webiano.digital 2026 |
| **exit** ทุกกรณี | 60–75% ของ enter | — | hallmark reference |

- ตอบสนองภายใน 100 ms จึงรู้สึก "เกิดขึ้นทันที"; **500 ms ขึ้นไปเริ่มรู้สึกหน่วง** · focus ring / keyboard nav = **0 ms** (ห้ามหน่วง)

## 3) ติดตั้ง registry ที่ใช้กับ shadcn/ui (คำสั่งที่ตรวจแล้ว)
| ชุด | คำสั่ง | หมายเหตุ |
|---|---|---|
| shadcn/ui หลัก | `npx shadcn@latest init` | ต้องมี Tailwind v4 |
| **Animate UI** (Lucide ครบชุด) | `npx shadcn@latest add @animate-ui/icons-lucide-bell` | เอกสารทางการยืนยัน 27 ต.ค. 2026 · ใช้ prop `animateOnHover` |
| **lucide-animated** (350+ ไอคอน) | `npx shadcn@latest add https://lucide-animated.com/r/bell.json` | รูปแบบ URL registry จาก wiki 2026 |
| **Its Hover** (ไอคอนขยับ) | `npx shadcn@latest add https://itshover.com/r/bell.json` | รูปแบบเดียวกับข้างบน |
| **Hugeicons Animated** (179 ไอคอน) | `npx shadcn@latest add @hugeicons-animated/<icon>` | เช่น `notification-03`, `alarm-clock` |
| **shadcn animated** (alpha, MIT) | `npx shadcn-animated add button` | CLI ของตัวเอง |
| **Wensity** (91 คอมโพเนนต์ MIT) | `npx shadcn@latest add @wensity/wensity-base` แล้วค่อย `@wensity/text-shimmer` | ต้องมี React 18+ · Tailwind v4 |
| **MicroKit UI** (54 microinteraction) | ตรวจ registry URL จากหน้าเว็บก่อนใช้ | ยังไม่ยืนยันรูปแบบคำสั่ง |

> ⚠️ รายงานดิบของทีมแต่งคำสั่งขึ้นมา 3 จุด (`lucide-animated/icons`, `microkit-ui/components`, `wensity/text-motion`) — **ห้ามใช้** ใช้ตารางนี้แทน

## 4) โค้ดตั้งต้น — ปุ่ม + ไอคอนที่ขยับตอน hover
```tsx
// components/animated-action-button.tsx  (Tailwind v4 + Motion)
import { motion, useReducedMotion } from "motion/react"

export function ActionButton({ label }: { label: string }) {
  const reduce = useReducedMotion()
  return (
    <motion.button
      whileHover={reduce ? undefined : { y: -2 }}
      whileTap={reduce ? undefined : { scale: 0.98 }}
      transition={{ duration: 0.15, ease: "easeOut" }}   // 150 ms ตามตาราง
      className="group inline-flex items-center gap-2 rounded-xl border px-4 py-2
                 transition-colors duration-150 hover:bg-neutral-900 hover:text-white"
    >
      {label}
      <motion.span
        aria-hidden
        className="inline-block"
        whileHover={reduce ? undefined : { rotate: -45 }}
        transition={{ duration: 0.18, ease: "easeOut" }}
      >
        →
      </motion.span>
    </motion.button>
  )
}
```

## 5) ไอคอนแบบ "animate on hover" (ไม่ใช้ Motion ก็ได้ — CSS อย่างเดียว)
```css
/* globals.css — เพิ่มหลัง @import "tailwindcss" */
@media (prefers-reduced-motion: no-preference) {
  .icon-hover { transition: transform 150ms ease-out, opacity 150ms ease-out; }
  .group:hover .icon-hover { transform: translateX(2px) rotate(-8deg); }
}

@media (prefers-reduced-motion: reduce) {
  .icon-hover, .group:hover .icon-hover { transform: none; transition: opacity 150ms linear; }
}
```

## 6) Accessibility (ขาดไม่ได้)
- `prefers-reduced-motion: reduce` → ยุบการเคลื่อนที่เหลือ opacity (ไม่ใช้ `transition: none` เพราะ `transitionend` ไม่เกิด)
- ปุ่มที่ animation = ต้องมี `aria-label` ถ้าเป็นไอคอนล้วน
- สถานะโหลด/สำเร็จ → ใส่ `role="status"` หรือ `aria-live="polite"`
- focus ring ต้องมองเห็นตลอดเวลา (`focus-visible:ring-2 focus-visible:ring-offset-2`) · ห้ามใช้ flashing/strobe, parallax, autoplay video, infinite loop

## 7) เช็กลิสต์ก่อนส่งงานหน้าเว็บ
- [ ] `python3 bin/check_frontend.py <file.html>` ต้อง PASS (ตรวจ 7 ข้ออัตโนมัติ: hover/focus/active/reduce-motion/ms/autoplay/aria)
- [ ] ระยะเวลา animation ตรงตารางข้อ 2 (ไม่เกิน 300 ms ยกเว้นงานฉลอง)
- [ ] ไอคอนที่สื่อการกระทำ มี animation ตอน hover/press
- [ ] มีบล็อก `prefers-reduced-motion` ในไฟล์ CSS
- [ ] ไม่มี animation เล่นเองเกิน 2 อย่างต่อหน้า · วัด CLS ≤ 0.1
- [ ] ผ่าน `npx tsc --noEmit` และ `npm run build`

## 8) แหล่งอ้างอิง
- NN/g ผ่าน learnhypersheets — https://learnhypersheets.com/en/learn/ui-ux/microinteractions-animation
- uxmagic (2026) — https://uxmagic.ai/fr/blog/ui-micro-interactions-saas-guide
- webiano.digital (2026) — https://webiano.digital/knowledge-base/design/ui-design/microinteraction/
- hallmark reference — https://github.com/siriamstudio-codebase/hallmark-claude-design/blob/main/skills/hallmark/references/microinteractions.md
- shadcn/ui CLI — https://ui.shadcn.com/docs/cli · registry examples — https://ui.shadcn.com/docs/registry/examples
- Animate UI icons — https://animate-ui.com/docs/icons/lucide-icons (27 ต.ค. 2026)
- shadcn animated / lucide-animated / Hugeicons — https://www.shadcn.io/awesome/animations
- Wensity registry — https://github.com/wensity/registry
