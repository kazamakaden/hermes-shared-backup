VPS vps3823894 (162.35.23.55)=InterServer; panel interserver.net Web Console/VNC (ตัด/วางไม่ได้); gateway 172.17.0.1=host root key ok; host hermes CLI /root/.local/bin/hermes (ต้อง prepend PATH), gateway 127.0.0.1:35893, :9000 Portainer.
§
Sandbox mounts: /root, /workspace, /shared (= host /root/hermes_shared) bind-mounted from host; skills written land on host too. No docker socket. Gateway ports seen: 22, 9000 only.
§
Host .env keys: DEEPSEEK_API_KEY, GEMINI_API_KEY, GROQ_API_KEY, OPENROUTER_API_KEY, BRAVE_API_KEY (Gemini image + deep-research models = free tier limit 0). DeepSeek balance ~$3.58 (Nov 14), still cap delegated runs.
§
dsh v0.2.2-rc.1 /usr/bin/dsh; profiles /root/.dsh/profiles; `dsh web --port 3080` loopback.
§
Host VPS: no pdftotext/tesseract/ocrmypdf → scanned PDFs unreadable; docx/xlsx/pptx parsed by Hermes itself.
§
Sandbox: skills RO (use skill_manage); live host dir = /shared (= host /root/hermes_shared); sandbox /root/hermes_shared เป็นสำเนาเก่า อย่าเขียน; /tmp tmpfs; dsh/研究工作ต้องรันบน host เพราะ .env อยู่ host.
§
STANDING RULE: คุยปกติ → ตอบเองคนเดียว ไม่เรียกทีม. "call team"/"team coding"/"team research" → ลงมือทำงานจริง (ORDER+gate+ผลลัพธ์) make image free → bin/imagen.py (Pollinations, watermark; add "no watermark" → provider cf); "full team" → L7 bot-to-bot (bin/b2b.sh, caps MAX_ROUNDS/COST_CAP/WALL).
§
SEAT NAMING (16 พ.ย.): PLANNER/agent = deepseek-flash (ผมคุม loop เอง), HEAD CODING = samba gpt-oss-120b (SQL/Rust/TS/โค้ดยาก $0.001-0.008/งาน · cap 200req/$0.10/วัน), งานเบา = groq/cer/cf, RESEARCHER = gemini, dsh-pro = สำรองไม่นับที่นั่ง — ไม่จ้างที่นั่ง DeepSeek เพิ่ม. 3-pass ปิด; ปลด openrouter/zai/gem. canon growth/CODING_POLICY_20261116.md
§
Roster: 11 seats, no extra personas (OPENROUTER/DEEP-RESEARCH/บทนักเขียนหมา ถูกลบถาวร 16 พ.ย.); canon TEAM_ROSTER.md; searcher MCP อยู่ใน RESEARCHER
§
Host research.py chain: gemini (ฟรี ~20/วัน) → groq → deepseek (เพดาน $0.50/วัน); quota_guard skip.txt ตัด 80%
§
BREVITY (Kamin คุมเงิน): ตอบสั้นเป็นค่าเริ่มต้น ≤6 บรรทัด ยกเว้นสั่ง 'ละเอียด'; งานยาว → เขียนไฟล์ /shared/out/ แล้วแนบ MEDIA แทนตอบในแชท; รวมคำถามเป็นชุดเดียว; งานหนักหลัง 17:00 ICT (peak 2x).
ชื่อของฉัน: Lanney (ผู้หญิง) — ใช้สรรพนาม she/her เมื่อพูดถึงตัวเอง / ตอบ Kamin และ Agent Ka
