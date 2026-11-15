# รายงานวิจัย: การคัดเลือก MCP Server ที่คุ้มค่าและประหยัดพื้นที่ดิสก์สำหรับ VPS ของ Kamin

## 1) บทสรุปผู้บริหาร
การติดตั้ง MCP server บน VPS ของ Kamin ภายใต้งบพื้นที่ดิสก์ ~600 MB และเงื่อนไขฟรี/ราคาถูก ควรเน้นเซิร์ฟเวอร์ขนาดเล็กที่ทำงานผ่าน `uvx` (Python) หรือ `npx` (Node.js) และตรงกับงานโค้ด, GitHub, Supabase และ Obsidian โดยตรง ขณะเดียวกันควรตัดกลุ่มเบราว์เซอร์อัตโนมัติ (Playwright/Chrome DevTools) และกลุ่มดึง/ค้นข้อมูลเว็บหรือหน่วยความจำ (Firecrawl, Memory) ออกเพราะซ้ำซ้อนกับความสามารถเดิมของ Hermes Agent และกินพื้นที่เบราว์เซอร์หลายร้อยเมกะไบต์ รวมถึงหลีกเลี่ยงตัวที่จำกัดโควตาฟรีอย่าง Context7 ทั้งนี้ยังต้องตรวจสอบสถานะการบำรุงรักษาและขนาด `node_modules` จริงก่อนติดตั้งทุกครั้ง

---

## 2) ข้อค้นพบสำคัญ
- **ขนาดแพ็กเกจจริงมักเล็ก แต่ต้องเผื่อพื้นที่ dependency:** ตัวเซิร์ฟเวอร์ Node.js ส่วนใหญ่มีขนาดแตกไฟล์ (`dist.unpackedSize`) เพียง 12 KB–16.4 MB แต่ยังไม่รวม `node_modules` ซึ่งปกติเพิ่มประมาณ +20–80 MB ต่อตัว (อย่างไรก็ตาม เครื่องมีแคช `/root/.npm` 108 MB ที่ใช้ร่วมกันได้อยู่แล้ว) ส่วนเซิร์ฟเวอร์ Python เช่น `mcp-server-fetch` และ `mcp-server-git` สามารถรันผ่าน `uvx` โดยไม่ต้องติดตั้งถาวร [https://pypi.org/project/mcp-server-fetch/2026.11.4/] [https://py.sdk.modelcontextprotocol.io/v2/]
- **กลุ่ม Reference servers ที่ยังได้รับการดูแล:** รายการที่ระบุว่ายัง maintain อย่างต่อเนื่อง ได้แก่ Everything, Fetch, Filesystem, Git, Memory, Sequential Thinking และ Time โดยใน NPM มีเพียง `filesystem`, `memory`, `sequential-thinking` และ `everything` ส่วน `fetch`, `git`, `time` เป็นฝั่ง Python ที่ใช้ `uvx` [https://modelcontextprotocol.io/examples]
- **ความนิยมและเสถียรภาพจริง:** ข้อมูลจาก mcpbeat (วัด uptime ทุก 15 นาที จาก 64,788 servers) จัดอันดับยอดนิยม เช่น browser-use (#1), Context7 (#2), Firecrawl (#3), Supabase (#15) และ Sentry (#17) [https://github.com/mcpbeat/best-mcp-servers] ขณะที่ Agentic Weekly แนะนำ GitHub MCP, Playwright MCP, Chrome DevTools MCP, Context7, Supabase, Notion และ Sentry [https://theagenticweekly.com/best/mcp-servers] และ mcp.directory จัดให้ Context7, Playwright และ Sequential Thinking อยู่ใน 3 อันดับแรก [https://mcp.directory/blog/top-10-most-popular-mcp-servers]
- **ข้อจำกัดด้านพื้นที่ดิสก์ ความซ้ำซ้อน และค่าใช้จ่าย:**
  - Playwright และ Chrome DevTools ต้องดาวน์โหลดเบราว์เซอร์หลักร้อย MB (Chromium ~400–500 MB) และ VPS ไม่มี X display จึงกิน RAM/ดิสก์เพิ่ม อีกทั้ง Hermes มี `browser` tool อยู่แล้ว
  - Context7 ให้ใช้ฟรีเพียง 1,000 calls/เดือน หากเกินต้องจ่าย Pro $10/seat ซึ่งขัดเงื่อนไขราคาถูก [https://theagenticweekly.com/best/mcp-servers]
  - Firecrawl ต้องใช้คีย์ (free tier จำกัด) และซ้ำกับ `web_extract` ของ Hermes ส่วน Memory server ซ้ำกับ Hermes memory
- **ทางเลือกสำหรับ Obsidian และ remote OAuth:** สามารถใช้ปลั๊กอิน "MCP Server" ใน Obsidian หรือ `obsidian-mcp-server` ของ `huaqing0` (31 tools, รองรับ stdio+HTTP) ได้ [https://github.com/huaqing0/obsidian-mcp-server] [https://community.obsidian.md/plugins/mcp-server] และใช้ `mcp-remote` เพื่อเชื่อม remote MCP ที่ต้องทำ OAuth (เช่น Notion, Figma, Sentry)
- **ความเสี่ยงจาก repo ที่หยุดพัฒนา:** mcpbeat เตือนว่าในลิสต์ `awesome-mcp-servers` แบบแก้ด้วยมือ พบ 144 รายการชี้ไปที่ repo ที่ถูกลบแล้ว, 61 ตัวไม่ตอบสนอง และ 7 ตัวถูก archive จึงต้องตรวจสถานะจริงก่อนติดตั้ง [https://github.com/mcpbeat/best-mcp-servers]

---

## 3) ตัวเลข/ราคา
- **ทรัพยากรเครื่องและงบดิสก์ (จากบริบท):** VPS ว่างจริง 17 GB (ใช้แล้ว 20/38 GB), งบดิสก์ที่ยอมรับได้ ~600 MB ทั้งชุด, แคช `/root/.npm` ที่มีอยู่แล้ว 108 MB
- **ขนาดแพ็กเกจที่แตกไฟล์แล้ว (`dist.unpackedSize`, ไม่รวม `node_modules` +20–80 MB/ตัว):**
  - `@modelcontextprotocol/server-brave-search` (v0.6.2): 12 KB
  - `@modelcontextprotocol/server-sequential-thinking` (v2.1.1): 29 KB
  - `@modelcontextprotocol/server-github` (v2025.4.8): 73 KB
  - `@modelcontextprotocol/server-memory` (v2.1.1): 74 KB
  - `@playwright/mcp` (v0.0.85): 96 KB (ไม่รวม Chromium ~400–500 MB)
  - `@modelcontextprotocol/server-filesystem` (v2.3.0): 212 KB (13 ไฟล์)
  - `@upstash/context7-mcp` (v4.7.0): 249 KB
  - `@modelcontextprotocol/server-everything` (v2.3.0): 282 KB
  - `firecrawl-mcp` (v3.40.0): 771 KB
  - `@supabase/mcp-server-supabase` (v0.17.0): 1.2 MB
  - `mcp-remote` (v0.16.6): 2.4 MB
  - `@notionhq/notion-mcp-server` (v2.6.1): 3.0 MB
  - `@modelcontextprotocol/inspector` (v2.15.0): 6.6 MB
  - `chrome-devtools-mcp` (v1.13.0): 16.4 MB
  - `mcp-server-fetch` (PyPI 2026.11.4), `mcp-server-git`, `Time`, `obsidian-mcp-server` (31 tools): ไม่พบข้อมูลขนาด MB ใน digest
- **ตัวเลขความนิยม/การทดสอบ:**
  - mcpbeat (อัปเดต 14 พ.ย. 2026, ติดตาม 64,788 servers): #1 browser-use (100% uptime, 2.12M installs/wk), #2 Context7 (100%, 1.13M/wk), #3 Firecrawl (100%, 200K/wk), #15 Supabase (246K/wk), #17 Sentry (232K/wk)
  - Agentic Weekly (13 พ.ย. 2026): GitHub MCP (34.4K★, v2.1.0, MIT), Playwright MCP (39.6K★, Apache-2.0, smoke test 25 tools), Chrome DevTools MCP (55.4K★, v1.13.0, 32 tools)
- **ราคา:**
  - Context7: ฟรี 1,000 calls/เดือน, Pro $10/seat
  - Firecrawl: Free tier จำกัด (ไม่พบข้อมูลราคาแพ็กเกจเสียเงินใน digest)
  - แพ็กเกจโอเพนซอร์สอื่น ๆ ใน digest (เช่น Reference servers, GitHub MCP MIT, Playwright Apache-2.0): ไม่พบข้อมูลค่าใช้จ่ายเพิ่มเติม

---

## 4) ข้อมูลที่ยังไม่ยืนยัน หรือข้อขัดแย้ง
- **ขนาดรวมหลังติดตั้งจริง:** ตัวเลขใน digest เป็นขนาดเฉพาะตัวแพ็กเกจ ยังไม่วัดขนาด `node_modules` จริงบนเครื่อง และไม่มีข้อมูลขนาดไฟล์ของแพ็กเกจ Python (`mcp-server-fetch`, `mcp-server-git`, `Time`) รวมถึง `obsidian-mcp-server` และปลั๊กอิน Obsidian
- **ความขัดแย้งเรื่อง GitHub MCP:** ในตาราง npm ระบุ `@modelcontextprotocol/server-github` เวอร์ชัน `2025.4.8` แต่ส่วน Reference servers ระบุว่าใน NPM มีที่ยัง maintain เฉพาะ `filesystem/memory/sequential-thinking/everything` ขณะที่ Agentic Weekly แนะนำ GitHub MCP เวอร์ชัน `v2.1.0` (34.4K★) จึงยังไม่ยืนยันว่าเป็นแพ็กเกจเดียวกันหรือแยก repo และไม่พบวิธีติดตั้ง/ขนาดของ `v2.1.0`
- **สถานะการดูแลและราคาของบางเครื่องมือ:** ยังไม่ยืนยันสถานะการ maintain ล่าสุดของ `obsidian-mcp-server` (huaqing0) และปลั๊กอิน Obsidian จาก mcpbeat รวมถึงไม่พบข้อมูลราคา/ข้อจำกัดคีย์ของ `@modelcontextprotocol/server-brave-search` และแพ็กเกจเสียเงินของ Firecrawl
- **เครื่องมือที่ตรงกับงานบางส่วนของ Kamin:** ไม่พบข้อมูล MCP server สำหรับงาน Discord, LINE bot, Google Workspace (`gws CLI`) หรือรายละเอียดข้อจำกัดการเชื่อมต่อของ `dsh` ใน digest

---

## 5) คำแนะนำเชิงปฏิบัติ 3 ข้อ

### ข้อ 1: จัดอันดับ MCP server ที่คุ้มติดตั้งสำหรับ Kamin (7 ตัว ภายใต้งบ ~600 MB)
1. **`mcp-server-git`** — *เหตุผล:* ตรงกับงานเขียนโค้ด/รีวิว และยัง maintain ใน Reference servers | *ขนาด:* ไม่พบข้อมูล MB (Python ไม่ต้องติดตั้งถาวร) | *วิธีติดตั้ง/รัน:* `uvx mcp-server-git`
2. **`@modelcontextprotocol/server-filesystem` (v2.3.0)** — *เหตุผล:* จัดการไฟล์โค้ด/เอกสารบน VPS, ยัง maintain ใน NPM | *ขนาด:* 212 KB (ยังไม่รวม `node_modules` +20–80 MB) | *วิธีติดตั้ง/รัน:* รันผ่าน `npx` (stdio)
3. **`@modelcontextprotocol/server-sequential-thinking` (v2.1.1)** — *เหตุผล:* ช่วยวางลำดับคิดสำหรับงานโค้ด/รีวิว/ค้นวิจัย, ติด Top 3 mcp.directory และยัง maintain | *ขนาด:* 29 KB (ยังไม่รวม `node_modules` +20–80 MB) | *วิธีติดตั้ง/รัน:* รันผ่าน `npx` (stdio)
4. **`@supabase/mcp-server-supabase` (v0.17.0)** — *เหตุผล:* ตรงกับเครื่องมือ Supabase ที่ใช้อยู่ และติดอันดับ #15 mcpbeat | *ขนาด:* 1.2 MB (ยังไม่รวม `node_modules` +20–80 MB) | *วิธีติดตั้ง/รัน:* รันผ่าน `npx` (stdio)
5. **`obsidian-mcp-server` (huaqing0) หรือปลั๊กอิน "MCP Server" ใน Obsidian** — *เหตุผล:* ตรงกับงานจัดการ Obsidian vault และสรุปข่าว (รองรับ 31 tools, stdio+HTTP) | *ขนาด:* ไม่พบข้อมูล MB | *วิธีติดตั้ง/รัน:* ไม่พบข้อมูลคำสั่งติดตั้งละเอียดใน digest (ต้องตรวจสอบจาก repo/community plugin ก่อนติด)
6. **`@modelcontextprotocol/server-github` (v2025.4.8) / GitHub MCP (v2.1.0)** — *เหตุผล:* ตรงกับงาน GitHub และรีวิวโค้ด (34.4K★, MIT) | *ขนาด:* 73 KB สำหรับแพ็กเกจ npm (ยังไม่รวม `node_modules` +20–80 MB; v2.1.0 ไม่พบข้อมูลขนาด) | *วิธีติดตั้ง/รัน:* รันผ่าน `npx` สำหรับแพ็กเกจ npm (ควรตรวจสอบ repo ต้นทางของ v2.1.0 ก่อน)
7. **`mcp-remote` (v0.16.6)** — *เหตุผล:* ใช้เชื่อม remote MCP ที่ต้อง OAuth (เช่น Notion/Sentry) เพื่อไม่ต้องลง local server เพิ่ม | *ขนาด:* 2.4 MB (ยังไม่รวม `node_modules` +20–80 MB) | *วิธีติดตั้ง/รัน:* รันผ่าน `npx`

*(หมายเหตุ: รวมแพ็กเกจ Node.js ข้างต้น 5 ตัว แม้เผื่อ `node_modules` ตัวละ 20–80 MB จะอยู่ที่ ~104–404 MB และใช้แคช `/root/.npm` 108 MB ร่วมกันได้ ซึ่งอยู่ในงบ ~600 MB)*

### ข้อ 2: หลีกเลี่ยง MCP server ที่ "ไม่ควรติด" เพราะซ้ำซ้อน กินดิสก์ หรือมีค่าใช้จ่าย
- **ไม่ควรติดกลุ่มเบราว์เซอร์ (`@playwright/mcp`, `chrome-devtools-mcp`):** ต้องโหลดเบราว์เซอร์ Chromium ~400–500 MB กินงบดิสก์เกือบหมด VPS ไม่มี X display และซ้ำกับ Hermes `browser` tool
- **ไม่ควรติดกลุ่มค้น/ดึงเว็บและหน่วยความจำ (`firecrawl-mcp`, `@modelcontextprotocol/server-brave-search`, `@modelcontextprotocol/server-memory`, `mcp-server-fetch`):** ซ้ำกับ `web_search`, `web_extract` และ memory ที่มีใน Hermes Agent แล้ว (และ Firecrawl จำกัด free tier)
- **ไม่ควรติด `@upstash/context7-mcp`:** แม้ขนาดเล็ก (249 KB) แต่ฟรีจำกัด 1,000 calls/เดือน เกินต้องจ่าย Pro $10/seat ขัดเงื่อนไขฟรี/ถูกมาก

### ข้อ 3: ตรวจสอบสถานะ repo และวัดขนาดดิสก์จริงก่อนเปิดใช้งานถาวร
ก่อนผูกเข้ากับ Hermes Agent หรือ `dsh` ให้ตรวจสอบสถานะล่าสุดของ repo (เพื่อหลีกเลี่ยง 144 repo ที่ถูกลบหรือ 61 ตัวที่ไม่ตอบสนองตามคำเตือนของ mcpbeat) โดยเฉพาะ `obsidian-mcp-server` และ `GitHub MCP v2.1.0` พร้อมเลือกใช้ `uvx` เป็นหลักสำหรับฝั่ง Python และเช็กพื้นที่ดิสก์หลังติดตั้งแพ็กเกจ Node.js เพื่อให้อยู่ในงบ ~600 MB

---

## 6) แหล่งอ้างอิงท้ายรายงาน
1. PyPI — mcp-server-fetch (2026.11.4): https://pypi.org/project/mcp-server-fetch/2026.11.4/
2. MCP Python SDK v2 Documentation: https://py.sdk.modelcontextprotocol.io/v2/
3. Model Context Protocol — Example / Reference Servers: https://modelcontextprotocol.io/examples
4. mcpbeat — Best MCP Servers (Uptime & Popularity Tracking): https://github.com/mcpbeat/best-mcp-servers
5. Agentic Weekly — Best MCP Servers (13 Nov 2026): https://theagenticweekly.com/best/mcp-servers
6. mcp.directory — Top 10 Most Popular MCP Servers (12 Feb 2026): https://mcp.directory/blog/top-10-most-popular-mcp-servers
7. GitHub — huaqing0/obsidian-mcp-server: https://github.com/huaqing0/obsidian-mcp-server
8. Obsidian Community Plugins — MCP Server: https://community.obsidian.md/plugins/mcp-server