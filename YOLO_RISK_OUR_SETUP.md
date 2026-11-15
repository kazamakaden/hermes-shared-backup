# YOLO ให้ Agent Ka — ตอบจากความเสี่ยงจริงของเครื่องเรา (15 พ.ย. 2026)

**สรุปคำตอบ:** เปิดได้ แต่ **เปิดโล่งตอนนี้ = ไม่ปลอดภัย** เพราะ docker ในเครื่องเราคุมแค่ container ไม่ได้คุม 2 ทางที่อันตรายจริง: **ssh ไป root@host** และ **bind mount /shared ที่ลบแล้วลบจริงบน host**

---

## 1) YOLO คืออะไร (ข้อเท็จจริง)
โหมด `--dangerously-skip-permissions` = agent ไม่ถามก่อนรัน Bash / เขียนไฟล์ / ยิงเน็ต
เกณฑ์ตัดสินที่ถูกต้องไม่ใช่ "งานนี้เล็กไหม" แต่คือ **"ถ้า agent พลาด blast radius ครอบอยู่ไหม"**

## 2) ความเสี่ยงที่ *เครื่องเรา* มีจริง (ไม่ใช่ทฤษฎี)

| ช่องทาง | อะไรเกิดขึ้นได้ | Docker กันได้ไหม |
|---|---|---|
| `ssh root@172.17.0.1` (ไม่ต้องรหัส) | YOLO รันคำสั่งบน host ได้ทุกอย่าง: ลบไฟล์, แก้ crontab, อ่าน 39 คีย์ | **ไม่ได้** — ssh ออกจาก container ตรงถึง host |
| `/shared` = bind mount host | `rm -rf /shared/*` = ลบของจริงบน host ทันที ไม่มี snapshot | **ไม่ได้** |
| `.env` 39 คีย์ (DeepSeek/Gemini/Groq/Brave/Supabase/Discord) | `curl` ส่งคีย์ออกนอกได้ในคำสั่งเดียว | **ไม่ได้** |
| Discord bot token | โพสต์/ลบข้อความในนามบอทได้ | **ไม่ได้** |
| docker CLI (ไม่มี socket) | สั่ง docker จาก container ไม่ได้ → ต้อง ssh ไป host = กลับไปเสี่ยงข้อ 1 | บางส่วน |

## 3) บทเรียนจากผู้ให้บริการอื่น (อ้างอิง)
- Deny-list เป็นด่านหลักที่ได้ผลจริง — 3 กลุ่มที่ต้องบล็อก: **ทำลายไฟล์** (`rm -rf`, `find -delete`, `dd of=`), **ทำลาย git** (`push --force`, `reset --hard`, `clean -fd`), **ทำคีย์รั่ว** (เขียน `.env`, `curl … | sh`) · rulesell.com/topic/yolo-mode
- Sandboxing เป็นการลด blast radius ไม่ใช่การให้อภัย: ต้องแยกสิทธิ์และกำหนดขอบเขตข้อมูล · support.claude.com agent-containment
- OWASP: ต้องถือ output ของ agent เป็นโค้ดที่ยังไม่น่าเชื่อถือ · cheatsheetseries.owasp.org

## 4) ถ้าจะเปิด — ตั้งแบบนี้ (4 ข้อ)
1. **Deny patterns ก่อนเปิด YOLO** — บล็อก 3 กลุ่มข้างบน + `ssh *`, `crontab`, `rm -rf /*`
2. **ให้ YOLO เห็นคีย์น้อยที่สุด** — session ทดสอบไม่ควรมี Discord token / Supabase token
3. **ตัด ssh-to-host ออกจาก session ที่ YOLO** — ให้ทำงานจบใน container (งาน host ค่อยเปิด session ปกติ)
4. **เขียนทุกคำสั่งลง log** + เก็บ 7 วัน (กู้หลักฐานได้)

## 5) ห้ามเด็ดขาด 3 ข้อ
1. ห้าม YOLO ใน session ที่มี `ssh root@host` + คีย์ครบ — เสี่ยงยกระดับจาก container ไป host
2. ห้าม YOLO กับงานที่เขียนทับ `config.yaml`, `cron`, `.env`
3. ห้าม YOLO กับเนื้อหาจากเว็บที่ยังไม่ตรวจ (prompt injection → สั่งลบ/ส่งข้อมูล)

## 6) คำตอบตรง ๆ
- **ใช้ Docker ทดสอบโค้ด** → YOLO คุ้ม ความเสี่ยงต่ำ (ทดสอบใน /tmp, ไม่แตะ /shared)
- **งานดูแลระบบ/ไฟล์จริง/cron/คีย์** → **ไม่ควร YOLO** แม้มี docker
- ทางสายกลางที่แนะนำ: เปิด auto-approve เฉพาะคำสั่งอ่าน/ทดสอบใน `/tmp` + deny-list + log แล้วเก็บงาน host ไว้ให้ผมถามพี่เหมือนเดิม
