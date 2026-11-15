# NotebookLM (ชื่อใหม่: Gemini Notebook) — ต่อเข้ากับทีมเราอย่างไร
อัปเดต 14 พ.ย. 2026 · สถานะ: **เชื่อมต่อสำเร็จแล้ว (auth ผ่าน, ทดสอบ ask จริงแล้ว)**

## สถานะปัจจุบัน (ยืนยันด้วยการรันจริง)
- CLI: `notebooklm` v0.8.6 ใน venv `/root/.local/venvs/nlm` (53 MB) · wrapper `bin/nlm.sh`
- auth: `Token fetch ✓` · 16 cookies · SID ครบ (`.google.com`, `notebook.google.com`)
- Notebook ที่มี: **`e3a37b33-d6f2-4025-923f-e5439d176429` — "วิจัย AI 2026 - ทีม Kamin"**
- Source ที่ใส่แล้ว: `ai-breakage-2026.md` (สถานะ ready)
- ทดสอบ `ask` แล้ว: ตอบเป็นภาษาไทย มี citation [1]–[5] ชี้ไปยัง source จริง
- ค่าใช้จ่าย: **$0** (ใช้สิทธิ์บัญชี Google ของ Kamin ไม่แตะ API key ใด ๆ)
- วิธีแก้ปัญหาที่เจอ: Chrome/Cookie-Editor export **ไม่ครบ** เพราะ `SID` เป็น httpOnly →
  ต้องได้ `SID` จาก Firefox+extension หรือ Chrome DevTools แล้วประกอบ JSON เอง (16 cookies)

## ข้อเท็จจริงที่ต้องรู้ก่อน
| เรื่อง | สถานะ |
|---|---|
| API ทางการของ NotebookLM เวอร์ชันผู้ใช้ทั่วไป (notebooklm.google.com) | **ไม่มี** — Google ไม่เปิด public API |
| ชื่อ produk | พ.ค. 2026 Google rebrand เป็น **Gemini Notebook** (ลิงก์เดิม redirect) |
| API ทางการที่มีจริง | **NotebookLM Enterprise** ผ่าน Discovery Engine API (`v1alpha`) — ต้องมี GCP project + เปิด `discoveryengine.googleapis.com` + สิทธิ์ Enterprise |
| Enterprise API ทำอะไรได้ | สร้าง/ลิสต์ notebook, เพิ่ม source (web, text, YouTube, Drive, ไฟล์), audio overview — **แต่ไม่มี chat/query ใน REST** |
| ทางที่ไม่ทางการ | `notebooklm-py` v0.8.6 (teng-lin, ~20k stars) ใช้ batchexecute ของหน้าเว็บ — ได้เกือบทุกฟีเจอร์รวม chat/query/รายงาน/podcast |
| ความเสี่ยง | ใช้ API ที่ไม่มีเอกสาร → Google เปลี่ยนได้โดยไม่แจ้ง (ตรงกับสาเหตุ "AI แตก" ข้อ 1 ใน `research/ai-breakage-2026.md`) |

## สิ่งที่ติดตั้งแล้วในเครื่องนี้
- venv แยก: `/root/.local/venvs/nlm` (**53 MB**)
- CLI: `notebooklm` (เวอร์ชัน 0.8.6) + `notebooklm-mcp`, `notebooklm-server`
- wrapper ของทีม: `bin/nlm.sh` → เรียก CLI ได้จากทุกที่
- ยังไม่มี credential: ต้องมี session ของบัญชี Google ของ Kamin

## 3 ทางเลือก (เลือก 1)
### A. import cookies (เร็วสุด, ต้องให้ข้อมูลอ่อนไหว)
1. เปิด https://notebooklm.google.com ในเบราว์เซอร์ของคุณ (ล็อกอินอยู่แล้ว)
2. export cookies เป็น JSON (นามสกุล `.json`) ด้วยส่วนขยายเบราว์เซอร์
3. ส่งไฟล์มา → `bin/nlm.sh auth import-cookies <file>` → `bin/nlm.sh auth check`
- ⚠️ cookie = สิทธิ์เข้าถึงบัญชีชั่วคราว: ห้ามโพสต์ในที่สาธารณะ, ใช้แล้วลบทิ้ง, และ logout ได้ด้วย `bin/nlm.sh auth logout`

### B. login ผ่านเบราว์เซอร์ที่ผมเปิดให้ (คุณพิมพ์รหัสเอง)
- ผมเปิดหน้า login, คุณล็อกอินเอง, ผมเก็บ storage state — ผมไม่เห็นรหัสผ่าน
- ต้องมีเบราว์เซอร์ที่รันบนเครื่องนี้ได้ หรือใช้ browser tool ของ Hermes

### C. ไม่เชื่อมเลย (ปลอดภัยสุด)
- ผมเขียน digest/สรุปจากแหล่งจริง (แบบ `research/ai-fight-2026.digest.md`) แล้ว **คุณอัปโหลดเข้า NotebookLM เอง**
- ได้ podcast/รายงานจาก NotebookLM โดยไม่ต้องให้ credential ใคร

## คำสั่งที่ใช้บ่อย (หลัง auth ผ่าน)
```bash
bin/nlm.sh list                      # ดู notebook ที่มี
bin/nlm.sh create "วิจัย AI 2026"     # สร้างใหม่
bin/nlm.sh use <id>                  # เลือก notebook
bin/nlm.sh ask "สรุป 3 ข้อ"          # ถามแบบอ้างอิง source
bin/nlm.sh auth check                # ตรวจสถานะ
```

## กฎของทีม (ต่อจาก ZONE RULES)
- N1: credential/cookie **ห้ามส่งในแชทสาธารณะ** และห้าม commit ลง git
- N2: สร้าง notebook ได้ แต่ **ห้าม share แบบ public** โดยไม่ขออนุญาต
- N3: ใช้ NotebookLM เฉพาะ "อ่านแหล่งที่เราคัดแล้ว" — ห้ามใช้แทนการค้นเว็บตรง เพราะ citation ต้องตรวจได้
- N4: ถ้า CLI พังเพราะ Google เปลี่ยน batchexecute → รายงานทันที อย่าแก้ด้วยการเดา (ดู `guides/regression-playbook.md`)

## บทเรียนจากการลองจริง 14 พ.ย. 2026 — export จาก Chrome ไม่พอ
`auth import-cookies` ปฏิเสธไฟล์ที่ export จาก Chrome/Cookie-Editor ด้วยเหตุ:
`Error: Missing required cookies: SID` — เพราะ **`SID` เป็น cookie แบบ httpOnly** และ JavaScript
(ส่วนขยายทุกตัวที่ใช้ `document.cookie`) **อ่านไม่ได้** Chrome 127+ ยิ่งกันด้วย App-Bound Encryption
ทำให้ได้ชุด cookie ที่ไม่ครบ (มี `SAPISID`, `__Secure-1PSID`, `__Secure-3PSID`, `OSID` แต่ไม่มี `SID`)

ทางแก้ที่ใช้ได้:
1. **export จาก Firefox + Cookie-Editor** — Firefox WebExtension API (`browser.cookies`) อ่าน httpOnly ได้ → ได้ `SID` มาด้วย
2. **Chrome DevTools → Application → Cookies → `https://notebooklm.google.com` → หา `SID` → คัดลอก value**
   แล้วเติมเป็น object `{"domain": ".google.com", "name": "SID", "value": "...", "path": "/", "secure": true, "httpOnly": true}` ในไฟล์ JSON
3. ถ้ามีเบราว์เซอร์บนเครื่อง: `bin/nlm.sh login` (Playwright) จะเก็บ storage state ครบเอง — ไม่ต้อง export

