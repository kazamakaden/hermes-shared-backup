# สลับโมเดลหลักของ Agent Ka → groq (อนุมัติ 16 พ.ย. 2026 11:05 ICT)

## ทำไม
- ตัว agent รันบน `deepseek-flash` = ทุกเทิร์นมีค่าใช้จ่าย แม้ทีมจะปิด DeepSeek
- groq = ฟรี 300 คำขอ/วัน (ใช้จริง ~11) และ ใช้โมเดล `openai/gpt-oss-120b` ที่เราวัดได้ 14/14 ใน ENGINE_MATRIX

## คำสั่งที่เจ้าของต้องรันบน host (agent ทำเองไม่ได้: config.yaml อยู่นอก sandbox)
```bash
PATH=/root/.local/bin:$PATH
hermes config set providers.groq.api https://api.groq.com/openai/v1
hermes config set providers.groq.key_env GROQ_API_KEY
hermes config set model.provider custom:groq
hermes config set model.default openai/gpt-oss-120b
hermes config get model.provider
systemctl --user restart hermes-gateway
```
ถ้าคำสั่ง nested (`providers.groq.api`) ถูกปฏิเสธ → ใช้ `hermes model` (picker) แล้วเลือก Other compatible → Groq แทน

## สลับเฉพาะบทสนทนานี้ (ไม่ต้องรีสตาร์ท)
```
/model custom:groq:openai/gpt-oss-120b
```
คำสั่งนี้ทำงานทุกแพลตฟอร์มรวม Discord · ไม่ใส่ `--global` = มีผลเฉพาะ session

## ตรวจว่าติดจริง (ห้ามเชื่อคำสั่ง setup)
- เปิด session ใหม่ แล้วดูว่าเทิร์นนั้นตอบด้วยโมเดลอะไร (ถ้าเป็น groq = ติด)
- ตรวจรายการ: `hermes fallback list` / `hermes model` แสดง provider ปัจจุบัน

## ผลข้างเคียงที่ต้องรู้
| เรื่อง | deepseek-flash | groq gpt-oss-120b |
|---|---|---|
| ค่าใช้จ่าย | จ่ายต่อ token | **ฟรี** (300 คำขอ/วัน) |
| context | ยาวกว่า | 131,072 token |
| งานหลายเครื่องมือยาว ๆ | ดีกว่า | พอใช้ (matrix 14/14 แต่งานสั้น) |
| ใช้ร่วมกับทีม | แยกกัน | **แชร์ 300/วัน** — แชทเยอะจะกินโควตาทีม |

**กติกาใหม่:** ใช้ groq เป็นค่าเริ่มต้น · งานคิดยาก/หลายขั้นยาว ๆ ค่อยสลับ `/model deepseek` ชั่วคราว · ถ้าโควตา groq ถึง 80% (240 คำขอ) ให้หยุดแชทและแจ้ง
