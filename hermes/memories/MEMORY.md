VPS vps3823894 (162.35.23.55)=InterServer; panel interserver.net Web Console/VNC (ตัด/วางไม่ได้); gateway 172.17.0.1=host root key ok; host hermes CLI /root/.local/bin/hermes (ต้อง prepend PATH), gateway 127.0.0.1:35893, :9000 Portainer.
§
Sandbox mounts /root,/workspace,/shared(=host /root/hermes_shared); no docker socket, no .env; bridge 172.17.0.1 = JSON op (ping/post/put/read/run/status) แต่มี SSH เต็มรูป: ssh -i /root/.ssh/id_ed25519_full root@172.17.0.1 (14 ธ.ค.); NotebookLM ใช้ /shared/bin/nlm.sh (auth จาก Chrome profile host /root/nlm-chrome, dump ด้วย /shared/tmp/dump_cookies.py)
§
Host .env keys: DEEPSEEK/GEMINI/GROQ/OPENROUTER/BRAVE. Gemini=FREE TIER (pro/image limit 0); gemini-2.5-flash retired → gemini-3.5-flash; คีย์อยู่ host. DeepSeek balance ~$3.58 (พ.ย.) ยัง cap delegated runs.
§
dsh v0.2.2-rc.1 /usr/bin/dsh; profiles /root/.dsh/profiles
§
Host VPS: no pdftotext/tesseract/ocrmypdf → scanned PDFs unreadable; docx/xlsx/pptx parsed by Hermes itself.
§
Sandbox: skills RO; live host dir = /shared; /root/hermes_shared ใน sandbox เป็นสำเนาเก่า อย่าเขียน; /tmp tmpfs; dsh/วิจัย ต้องรันบน host.
§
ROLE (23 พ.ย.): Agent Ka = เลขา — สั่งงาน/ตรวจ/gate/รายงาน ไม่ลงมือเอง; วางแผน = dsh, โค้ด = Pi, batch = Ness; canon /shared/SECRETARY_MODE.md. คุยปกติ = ตอบเองคนเดียว; "call team" = ทำงานจริงผ่าน ORDER+gate; make image free → bin/imagen.py ("no watermark" → cf); "full team" → bin/b2b.sh.
§
SEAT NAMING (20 ธ.ค.): CODER/RESEARCHER = Gemini Helium (gemini-helium ฟรี) · FRONTEND = agy CLI (bin/agy.sh, Google acc) · งานเบา groq/cer/cf · DeepSeek ออกจากทีมโค้ด (dead.txt) · PLANNER = ตัวผม
§
Roster: 11 seats, no extra personas (OPENROUTER/DEEP-RESEARCH/บทนักเขียนหมา ถูกลบถาวร 16 พ.ย.); canon TEAM_ROSTER.md; searcher MCP อยู่ใน RESEARCHER
§
Host research.py chain: gemini (ฟรี ~20/วัน) → groq → deepseek (เพดาน $0.50/วัน); quota_guard skip.txt ตัด 80%
§
BREVITY (Kamin คุมเงิน): ตอบสั้นเป็นค่าเริ่มต้น ≤6 บรรทัด ยกเว้นสั่ง 'ละเอียด'; งานยาว → เขียนไฟล์ /shared/out/ แล้วแนบ MEDIA แทนตอบในแชท; รวมคำถามเป็นชุดเดียว; งานหนักหลัง 17:00 ICT (peak 2x).
§
GitHub push: host ~/.ssh/id_ed25519_kamin (acc kazamakaden); id_ed25519_github = deploy key hermes-shared-backup only