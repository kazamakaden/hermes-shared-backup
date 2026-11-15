# RAW WEB DIGEST — MCP servers (เก็บ 14 พ.ย. 2026)

## A. ขนาดแพ็กเกจจริง (วัดด้วย `npm view <pkg> dist.unpackedSize` ในเครื่องนี้)
| แพ็กเกจ | เวอร์ชัน | แตกไฟล์แล้ว |
|---|---|---|
| @modelcontextprotocol/server-filesystem | 2.3.0 | 212 KB (13 ไฟล์) |
| @modelcontextprotocol/server-memory | 2.1.1 | 74 KB |
| @modelcontextprotocol/server-sequential-thinking | 2.1.1 | 29 KB |
| @modelcontextprotocol/server-github | 2025.4.8 | 73 KB |
| @modelcontextprotocol/server-everything | 2.3.0 | 282 KB |
| @modelcontextprotocol/server-brave-search | 0.6.2 | 12 KB |
| @upstash/context7-mcp | 4.7.0 | 249 KB |
| @playwright/mcp | 0.0.85 | 96 KB (ไม่รวมเบราว์เซอร์ Chromium ~400-500 MB) |
| chrome-devtools-mcp | 1.13.0 | 16.4 MB |
| firecrawl-mcp | 3.40.0 | 771 KB |
| @notionhq/notion-mcp-server | 2.6.1 | 3.0 MB |
| @supabase/mcp-server-supabase | 0.17.0 | 1.2 MB |
| mcp-remote | 0.16.6 | 2.4 MB |
| @modelcontextprotocol/inspector | 2.15.0 | 6.6 MB |
| mcp-server-fetch (PyPI) | 2026.11.4 | Python, รันด้วย uvx ไม่ต้องติดตั้งถาวร — https://pypi.org/project/mcp-server-fetch/2026.11.4/ |
| mcp-server-git (PyPI) | — | รันด้วย `uvx mcp-server-git` — https://py.sdk.modelcontextprotocol.io/v2/ |
> หมายเหตุ: ตัวเลขนี้คือตัวเซิร์ฟเวอร์เอง ยังไม่รวม dependency ของ node_modules (ปกติ +20-80 MB ต่อตัว)
> ในเครื่องมี `/root/.npm` 108 MB อยู่แล้ว (แคช npm ที่ใช้ร่วมกันได้)

## B. Reference servers ที่ยัง maintain (modelcontextprotocol.io/examples)
Everything, **Fetch**, **Filesystem**, **Git**, **Memory**, **Sequential Thinking**, **Time** — https://modelcontextprotocol.io/examples
(NPM มีแค่ filesystem/memory/sequential-thinking/everything; fetch/git/time เป็น Python → ใช้ uvx)

## C. อันดับความนิยม/ความน่าเชื่อถือ
- mcpbeat (วัด uptime จริงทุก 15 นาที, 64,788 servers tracked, rebuild 14 พ.ย. 2026 04:38 UTC): #1 browser-use (uptime 100%, 2.12M installs/wk), #2 **Context7** (100%, 1.13M/wk), #3 **Firecrawl** (100%, 200K/wk), #15 Supabase (246K/wk), #17 Sentry (232K/wk) — https://github.com/mcpbeat/best-mcp-servers
- Agentic Weekly (ทดสอบจริง 13 พ.ย. 2026): แนะนำ **GitHub MCP** (MIT, 34.4K★, v2.1.0), **Playwright MCP** (Apache-2.0, 39.6K★, 0.0.85, smoke test 25 tools), **Chrome DevTools MCP** (55.4K★, 1.13.0, 32 tools), **Context7** (free 1,000 calls/เดือน, Pro $10/seat), **Supabase**, **Notion**, **Sentry** — https://theagenticweekly.com/best/mcp-servers
- mcp.directory top-10 (12 ก.พ. 2026): Context7 #1, Playwright #2, Sequential Thinking #3, ReactBits, Desktop Commander, Docfork, DeepWiki #10 — https://mcp.directory/blog/top-10-most-popular-mcp-servers
- mcpbeat เตือน: ในลิสต์ awesome-mcp-servers แบบมือแก้ พบ 144 รายการชี้ repo ที่ลบไปแล้ว, 61 ตัวไม่ตอบ, 7 ถูก archive → ควรเช็กสถานะจริงก่อนติด

## D. ความเสี่ยง/ข้อจำกัด
- Playwright/Chrome DevTools ต้องโหลดเบราว์เซอร์ (หลักร้อย MB) และ VPS ไม่มี X display → RAM/ดิสก์กินเพิ่ม, และ Hermes มี browser tool อยู่แล้ว
- Context7 ฟรี 1,000 calls/เดือน เกินต้อง Pro $10/seat → ขัดนโยบาย "ต้องถูก"
- Firecrawl ต้องคีย์ (free tier จำกัด) และ Hermes มี web_extract อยู่แล้ว
- mcp-remote ใช้เชื่อม remote MCP ที่ต้อง OAuth (เช่น Notion/Figma/Sentry)
- Memory server เก็บเป็น JSONL เล็กมาก แต่ซ้ำกับ Hermes memory
- Obsidian: ใช้ plugin "MCP Server" ใน Obsidian หรือ obsidian-mcp-server (huaqing0, 31 tools, stdio+HTTP) — https://github.com/huaqing0/obsidian-mcp-server , https://community.obsidian.md/plugins/mcp-server
