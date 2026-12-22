# One-page reading paper ("paper" to read aloud / hand to a teacher)

When the ask is a piece the owner reads out and shows a teacher/friend ("write paper i will read and say to my
teacher"), build **one A4 page, no deck**, and pick the language register first:

1. **Read-aloud is the default and it is ภาษาพูด, not ภาษาเขียน.** Academic prose comes back rejected ("it's still
   writer language, I want speaking language"). Open `สวัสดีครับ วันนี้ผมจะเล่าให้ฟังสั้น ๆ ว่า…`, use คือ / แหล่ะครับ /
   นะครับ / เอาจริง ๆ, no nominalisations (การ…, ความ…), clauses of one breath, paragraphs ≤4 lines, headings that are
   plain questions (`1 เริ่มจากเขียนเว็บ`, `2 ที่นั่งคือตำแหน่ง ไม่ใช่หุ่นยนต์`), close `สรุปสั้น ๆ ครับ … ขอบคุณครับ`.
   Put the opener in a tinted `เปิดเรื่อง` box and the close in a green `ปิดท้าย` box so the presenter sees where to
   start and stop.
2. **Written submission shape only when he says he will hand it in**: centred head (kicker → title → subtitle →
   `เรียบเรียงโดย Agent Ka` + date) → grey **บทคัดย่อ** → `1 ที่มาและคำถาม` · `2 วิธีออกแบบระบบ` · `3 ผลและข้อค้นพบ` ·
   `4 อภิปราย` · `5 บทสรุป` → `เอกสารอ้างอิง` → italic note with char count and estimated minutes.
3. **Explain jargon before naming it, in plain words + one analogy + one worked example** (he asks for "คำพูดน่าฟัง
   คนธรรมดาเข้าใจ และยกตัวอย่าง"): `ที่นั่ง = ตำแหน่งงาน, โมเดล = สมอง; เหมือนร้านอาหารที่มีคนรับออเดอร์ คนทำครัว
   คนชิมก่อนเสิร์ฟ`. Then one spoken sentence naming the main models, and an appendix page (`page-break-before:
   always`) carrying a seat → model → duty table plus a boxed example flow (`ORDER → ค้นเว็บ 3+ แหล่ง → ร่างรายงาน →
   gate ตรวจตัวเลข → ถึงมือคุณ`) drawn as flex chips. Caption the table with its source and date.
4. **Read the seat→model mapping from the live config (`bin/team.sh`, the newest `growth/*SWITCH*.md`), never from
   TEAM_ROSTER.md / TEAM_INFO.md** — those tables lag engine swaps; team.sh already names the new model.
5. Numbers still trace to the reference line; a comparison the agent cannot verify (a named ChatGPT version) is
   phrased structurally — "รุ่นล่าสุด", ชนะ/แพ้ด้านไหน — and that assumption is stated in one line, never guessed specs.
6. Fitting: build at `dpi=95` → look at the PNG. If only the reference block or the italic note spills to page 2, in
   this order: shrink `@page` margins (15→10–12 mm), body 10.4→10.1 pt, line-height 1.55→1.45, `h2` margins, trim
   ~100–200 chars, and move the note into the appendix. `len(doc)` must equal the intended count (script 1 page,
   optional appendix 2) — a page whose only content is a footnote line reads as a broken build.
7. Deliver just the PDF (`MEDIA:/tmp/<build>/<name>.pdf`) and one short line on length; do not attach the earlier
   deck version unless asked.
8. **Survive an evidence review before shipping — a teacher or a friend with Claude/ChatGPT will audit the claims.**
   Run one independent pass first with the ADVISOR seat (Antigravity CLI) over SSH, since agy is not on the sandbox
   PATH: `ssh -i /root/.ssh/id_ed25519_full root@172.17.0.1 'export PATH=$HOME/.local/bin:$PATH; cd /root/hermes_shared;
   bash bin/agy.sh -t 280 "<prompt>"'`. Copy the build script to the host, ask for a review only (`ห้ามแก้ไฟล์`) in
   ≤12 numbered points, then fix what is valid — it reliably catches label/register slips the author is blind to.
   Every comparison in a team-vs-product paper is checked against these nine, and each one came back as a correction:
   **answer every review round with a two-part list** — `แก้ตามข้อ …` (what changed, one line each) and `ไม่แก้ …`
   with the reason (e.g. technical terms kept in the appendix only) — and state the new page count + reading time.
   When the owner pastes a numbered critique from another model, walk it item by item and label each one fixed,
   partly true, or not applicable; silently rewriting hides which points were rejected.
   - **Name the baseline in the table header, not only in prose.** "ทีมเรา vs Claude/ตัวท็อป" is unfair and gets
     countered instantly, because the current apps already have web search with links, real file creation, MCP
     Gmail/Calendar, and scheduled tasks. Compare against **"ถามแชทครั้งเดียว / ยิง API เดี่ยว ไม่ต่อเครื่องมือ"**
     and add a blue `ขอบเขตและความซื่อตรงของตาราง` box that concedes verbatim what the apps now do; keep the real
     differentiators to: in-system number gate, runs on our machine, daily cost ceiling.
   - **State the base of every percentage.** "2 ใน 3 ชิ้นเลขผิด" and "ทำซ้ำ 1 ใน 3 → ต้นทุน +33%" are two different
     denominators; write the second as an explicit assumption (`สมมติว่าหนึ่งในสามของงานต้องย้อนแก้`) or the reader
     concludes 2/3 turned into 1/3.
   - **Compute the ratio from the source's full numbers.** 0.2836 ÷ 0.00469 = 60.5 → say "ราว 60 เท่า"; the rounded
     0.28 ÷ 0.005 = 56 would contradict the footnote you just cited. Print the division in the reference line.
   - **Any cost figure resting on free tiers carries the caveat** (`ใช้บริการฟรีเป็นหลัก ซึ่งมีโควตาและเปลี่ยน
     เงื่อนไขได้`) — otherwise it reads as unlimited scale.
   - **Blame the plumbing, not the model.** With Gemini-family or Antigravity CLI in the team, write `ท่อรับรูปยัง
     ไม่ได้ต่อ ถึงตัวโมเดลจะดูรูปได้`, never `ยังดูรูปไม่ได้`.
   - **Add a provenance line under the script**: `ตัวเลขทุกตัวมาจากไฟล์ในระบบตามรายการอ้างอิง ไม่ได้วัดซ้ำในเอกสารนี้`,
     and keep the source files in the reference list so a follow-up "ตัวเลขนี้มาจากไหน" has a citation.
   - **Date each figure against the config it describes.** When a cost figure predates an engine swap, write it in
     both places: caption `วัด 15 พ.ย. 2026 ก่อนสลับเป็น Helium 20 ธ.ค. — ยังไม่มีตัวเลขวัดใหม่หลังสลับ` and the same
     clause inside the reference line; otherwise the reader's first question is which era the number belongs to.
   - **Caption small samples and assumptions.** Say `จากงานเขียนแค่สามชิ้น` in speech and put
     `ตัวอย่าง “ผิด 2 ใน 3” มีขนาดเล็ก (n=3) และตัวเลข 33% เป็นการสมมติ ไม่ใช่ผลวัด` in the note box.
   - **Name the work unit behind any per-job cost** — `digest 50,000 ตัวอักษร + รายงาน 10,500 ตัวอักษร (โทเค็นเข้า
     14,395 / ออก 4,211)` — and say the competitor's price is list price while ours leans on free quota.
   - **State that internal source files are not public**: `ไฟล์อ้างอิงทั้งหมดเป็นเอกสารภายในระบบ ไม่ได้เผยแพร่สาธารณะ`.
9. **Label what a seat table column really holds.** The column is `สมอง / เครื่องมือที่ใช้`, not `โมเดล (สมอง)`:
   BRAVE (search API), GOOGLE (Workspace), SANDBOX (Docker) are tools/environments, not language models — say so in the
   table note and that the remaining seats are models. Call the gate `ด่านตรวจ (gate)` and state it is an automatic
   script: `คนตรวจ` in prose makes a reader believe a human sits there (it also hit the close and the comparison
   row). Keep output and input apart — `IMAGE สร้างรูป` vs `ส่งรูปเข้าไปให้ระบบดูไม่ได้` — or the two lines read as a
   contradiction.
10. **Speak decimals in cents, keep 4 decimals in the appendix.** In the spoken text say
   `ไม่ถึงครึ่งเซ็นต์สหรัฐ ประมาณ 0.005 ดอลลาร์ … ราว 28 เซ็นต์ หรือประมาณ 60 เท่า ตัวเลขละเอียดอยู่ในภาคผนวก`; the
   4-decimal pair (0.00469 / 0.28360) lives in the appendix table and reference line. 0.28 ÷ 0.0047 = 59.6 still
   rounds to the same "60 เท่า", so spoken rounding and the footnote never disagree. Do not write the slang term for
   'our pipeline' (e.g. `ท่อรับรูป`) — `ยังส่งรูปเข้าไปให้ระบบดูไม่ได้` is what an audience understands.
