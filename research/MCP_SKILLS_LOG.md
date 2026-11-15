

## 14 Nov 23:25 · MCP คืออะไร สถาปัตยกรรม
- Server features: Enables servers to provide core functionality including tools for AI actions, resources for context data, and prompts for interaction templates from and to the cli
- Server features: Enables servers to provide core functionality including tools for AI actions, resources for context data, and prompts for interaction templates from and to the cli
- <strong>Streamable HTTP Clients SHOULD support stdio whenever possible</strong>. It is also possible for clients and servers to implement custom transports in a pluggable fashion. 
- JSON-RPC messages MUST be UTF-8 encoded. The protocol currently defines two standard transport mechanisms for client-server communication: stdio, <strong>communication over standar
**แหล่ง:**
  - https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture
  - https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/docs/2026-07-28/learn/architecture.mdx
  - https://modelcontextprotocol.io/specification/2025-03-26/basic/transports


## 14 Nov 23:25 · MCP server ยอดนิยมสายโค้ด
- If you are setting up MCP for the first time, start with these three: <strong>Filesystem (let your agent read your project), GitHub (PRs, issues, code search),</strong> and Fetch (
- TL;DR: The best MCP servers in 2026 depend on the job: <strong>filesystem and Git for local code work, the official GitHub server for repo automation</strong>, Playwright or Chrome
- Official MCP Registry · Discover Model Context Protocol servers · GitHub Docs API Reference · Searching · Show only latest versions · Recently Updated · Loading servers · Retry · P
- A faster, safer way to build with AI: the GitHub MCP Registry centralizes MCP servers for effortless discovery, integration, and open collaboration.
**แหล่ง:**
  - https://www.developersdigest.tech/best/mcp-servers
  - https://dev.to/austriasoftwaroftwaredeveloper/best-mcp-servers-2026-10-worth-installing-tested-4l2f
  - https://registry.modelcontextprotocol.io/


## 14 Nov 23:25 · MCP สายฐานข้อมูล/ข้อมูล
- Around 150 stars, Apache-2.0, and the current release (v1.3.0) dates from <strong>July 2026</strong>. Verdict: the access model is the reason to run it. Distinct agent identity, on
- The best MCP servers for databases in 2026 are <strong>Postgres MCP Pro for self-hosted Postgres, the Supabase MCP for Supabase-hosted Postgres, and SQLite for local prototyping</s
- Snowflake&#x27;s server has no lineage or run history tool. BigQuery&#x27;s remote server has metadata and SQL only. <strong>MCP Toolbox is the best warehouse-side option here, bec
- A data warehouse MCP server is ... SQL — rather than as a database connection. <strong>BigQuery, Databricks, Snowflake, Redshift and Microsoft Fabric all publish one in 2026</stron
**แหล่ง:**
  - https://www.bytebase.com/blog/top-open-source-postgres-mcp-servers/
  - https://top-mcps.com/top-mcps-for-databases
  - https://weld.app/blog/mcp-servers-data-warehouse


## 14 Nov 23:55 · MCP สายเว็บ/ค้นหา/เบราว์เซอร์
- MCP server for fetch web page content using Playwright headless browser. - jae-jae/fetcher-mcp
- The exception is <strong>Brave Search MCP</strong>, which removed its free tier in February 2026 and now provides about $5 in monthly credits before metered billing begins, with a 
- <strong>BRAVE_MCP_HOST: HTTP server host (default: &quot;127.0.0.1&quot;).</strong> Binds to loopback only by default; set to &quot;0.0.0.0&quot; to expose the server on all interf
- <strong>Click on &quot;Deploy Server&quot;.</strong> Wait a few minutes for the server to deploy. Once ready, it will show a &quot;Started&quot; state. In the chat, type @ followed
**แหล่ง:**
  - https://github.com/jae-jae/fetcher-mcp
  - https://toolradar.com/guides/best-mcp-servers-for-web-search
  - https://github.com/brave/brave-search-mcp-server


## 15 Nov 00:26 · MCP ความปลอดภัย
- (Huang et al., 2026b) present an ... as least-privilege container and filesystem recommendations. <strong>Prompt injection has been recognized as the most critical vulnerability in
- Yet, MCP servers face urgent threats: prompt injection, where <strong>attackers trick AI models into running hidden commands</strong>, and tool poisoning, which manipulates the des
- <strong>Amazon received the report on April 20, 2026, deployed an initial fix on May 12, and issued full public disclosure under Security Bulletin 2026-047-AWS on June 26.</strong>
- To achieve maximum protection against MCP tool poisoning and other MCP-based attacks, <strong>use an MCP gateway, such as MCP Manager</strong>, which enforces always-on, zero-trust
**แหล่ง:**
  - https://arxiv.org/html/2603.22489v1
  - https://www.practical-devsecops.com/mcp-security-vulnerabilities/
  - https://labs.cloudsecurityalliance.org/research/csa-research-note-mcp-tool-poisoning-auto-execution-20260701/


## 15 Nov 00:57 · วิธีติดตั้ง MCP ใน ไคลเอนต์
- In your command line, try manually running the server (replacing username as you did in claude_desktop_config.json) to see if you get any errors: ... npx -y @modelcontextprotocol/s
- Alternatively, go to the Local ... Settings layout, to see connection status and look at the logs for any MCP servers. <strong>Add a manifest.</strong>json file to your MCP server 
- uv build npx @modelcontextprotocol/inspector --cli uvx --from ./dist/pypi_info-0.1.0-py3-none-any.whl pypi-info --method tools/list
- Command: npx -y mcp-proxy --port 8000 --host 0.0.0.0 --server stream npx -y @notionhq/notion-mcp-server · In TrueFoundry dashboard, select Deploy from Docker Image · Set Docker Ima
**แหล่ง:**
  - https://modelcontextprotocol.io/docs/2026-07-28/develop/connect-local-servers
  - https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop
  - https://mcp.so/blog/python-mcp-server


## 15 Nov 01:28 · MCP กับ Hermes/agent framework
- Understanding and mitigating security risks in MCP implementations in the Microsoft Security Community Blog. The .<strong>NET version of Agent Framework can be used together with t
- This post explains what MCP is, how servers and clients work, and how to connect MCP tools into the Microsoft Agent Framework with short, practical C# examples (stdio client, conve
- <strong>Enforce OAuth 2.1 or OIDC authentication on every remote server and apply least privilege and RBAC</strong>, because security enforcement lives outside MCP itself. Evaluate
- Two patterns address these challenges: <strong>progressive discovery, which controls when tool definitions enter context, and programmatic tool calling, which controls how tools ar
**แหล่ง:**
  - https://learn.microsoft.com/en-us/agent-framework/agents/tools/local-mcp-tools
  - https://jesseliberty.com/2026/10/06/mcp-and-microsoft-agent-framework/
  - https://aigrowthagent.co/articles/best-mcp-practices/


## 15 Nov 01:59 · Skills คืออะไร ต่างจาก MCP
- MCP: a live client-server protocol ... AI Context Stack · Once your Skill and MCP server are wired up, the real gap is <strong>governance maturity</strong>: MCP’s Enterprise-Manage
- While it looks like the skill is ... This is in contrast to <strong>an MCP tool, which once an agent chooses to use, is a straight forward API call under the hood, with clear input
- ... Agent Skills are <strong>a lightweight, open format for extending AI agent capabilities with specialized knowledge and workflows</strong>. At its core, a skill is a folder cont
- Format: a folder with SKILL.md plus optional scripts/, references/, and assets/ Required fields: only name and description in the YAML frontmatter · Progressive disclosure: about 1
**แหล่ง:**
  - https://atlan.com/know/ai-agent/ai-agent-skills/agent-skills-vs-mcp/
  - https://www.llamaindex.ai/blog/skills-vs-mcp-tools-for-agents-when-to-use-what
  - https://agentskills.io/home


## 15 Nov 02:30 · วิธีเขียน Skill ที่ดี
- <strong>Adhere to Strict Naming: The name field must be 1-64 characters, contain only lowercase letters, numbers, and hyphens (no consecutive hyphens), and must exactly match the p
- The specification recommends <strong>keeping SKILL.md under 500 lines and 5,000 tokens</strong> — just the core instructions the agent needs on every run. When a skill legitimately
- When the user asks about revenue, Claude reads SKILL.md, finds the reference to reference/finance.md, and calls bash to read just that file. The sales.md and product.md files remai
- You can incorporate more context (via additional files) into your skill that can then be triggered by Claude based on the system prompt. <strong>Progressive disclosure is the core 
**แหล่ง:**
  - https://github.com/mgechev/skills-best-practices
  - https://agentskills.io/skill-creation/best-practices
  - https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices


## 15 Nov 03:01 · แหล่งรวม Skill/Registry
- The agent skills ecosystem grew from one registry in December 2025 to <strong>eight major marketplaces by Q2 2026</strong>.
- Free and paid skills, loaded into your agent over MCP, with a money-back guarantee on paid ones. ClawHub, its own registry. <strong>In February 2026 researchers found 341 malicious
- Search 241 Claude Code skills, including all 19 official Anthropic skills, with a verified install command for 232. Deduped from the top lists, dead links removed. Updated October 
- <strong>Archcore skills</strong> - Plan, document, and review spec-driven development with Claude Code skills. Birdview - Map code architecture, scope changes, and review implement
**แหล่ง:**
  - https://www.agensi.io/learn/best-ai-agent-skills-marketplaces-2026
  - https://agentskillsmarketplace.dev/
  - https://awesomeclaude.ai/awesome-claude-skills


## 15 Nov 03:32 · ต้นทุน/โควตาของ MCP และ Skill
- Each connected MCP server loads tool definitions into every message, costing <strong>up to 18,000 tokens per turn</strong>. Here&#x27;s how to audit and reduce that overhead. Edite
- This one is new, and it is <strong>free</strong>. The 2026-07-28 MCP revision requires ttlMs and cacheScope on the results of tools/list, prompts/list, resources/list, resources/re
- Cloudflare&#x27;s engineering team disclosed in their February 2026 Code Mode write-up that <strong>their native MCP exposure totaled roughly 1.17 million tokens of tool definition
- Practical ceiling before degradation: <strong>5 to 7 connected MCP servers, per industry consensus in 2026. MCP context bloat happens when tool metadata from multiple MCP servers f
**แหล่ง:**
  - https://www.mindstudio.ai/blog/claude-code-mcp-server-token-overhead
  - https://workos.com/blog/mcp-server-token-cost
  - https://getunblocked.com/blog/mcp-tool-overload/


## 15 Nov 04:03 · ทางเลือกเบา: CLI แทน MCP
- Scalekit&#x27;s benchmark: MCP costs 4 to 32x more tokens. At 10,000 monthly operations: <strong>CLI costs about $3.20 vs MCP about $55.20</strong> using gh vs GitHub Copilot MCP. 
- MCP servers load tool definitions into context permanently. <strong>CLI tools cost nothing until called</strong>. Learn when each integration method is the right choice. Edited by 
- A practical 2026 guide: what the protocol actually is, how to build a server, what breaks in production, and the security rules you cannot skip. Aleksei AleinikovSenior Cloud Platf
- According to Gartner&#x27;s 2026 security predictions, <strong>25% of enterprise GenAI applications will experience at least five minor security incidents per year by 2028</strong>
**แหล่ง:**
  - https://www.firecrawl.dev/blog/mcp-vs-cli
  - https://www.mindstudio.ai/blog/mcp-vs-cli-ai-agents-token-costs-when-to-use
  - https://www.alekseialeinikov.com/en/blog/topics/ai/mcp-servers-explained-build-and-run-safely-2026


## 15 Nov 04:34 · MCP คืออะไร สถาปัตยกรรม
- Server features: Enables servers to provide core functionality including tools for AI actions, resources for context data, and prompts for interaction templates from and to the cli
- Server features: Enables servers to provide core functionality including tools for AI actions, resources for context data, and prompts for interaction templates from and to the cli
- <strong>Streamable HTTP Clients SHOULD support stdio whenever possible</strong>. It is also possible for clients and servers to implement custom transports in a pluggable fashion. 
- JSON-RPC messages MUST be UTF-8 encoded. The protocol currently defines two standard transport mechanisms for client-server communication: stdio, <strong>communication over standar
**แหล่ง:**
  - https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture
  - https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/docs/2026-07-28/learn/architecture.mdx
  - https://modelcontextprotocol.io/specification/2025-03-26/basic/transports


## 15 Nov 05:05 · MCP server ยอดนิยมสายโค้ด
- If you are setting up MCP for the first time, start with these three: <strong>Filesystem (let your agent read your project), GitHub (PRs, issues, code search),</strong> and Fetch (
- TL;DR: The best MCP servers in 2026 depend on the job: <strong>filesystem and Git for local code work, the official GitHub server for repo automation</strong>, Playwright or Chrome
- Official MCP Registry · Discover Model Context Protocol servers · GitHub Docs API Reference · Searching · Show only latest versions · Recently Updated · Loading servers · Retry · P
- A faster, safer way to build with AI: the GitHub MCP Registry centralizes MCP servers for effortless discovery, integration, and open collaboration.
**แหล่ง:**
  - https://www.developersdigest.tech/best/mcp-servers
  - https://dev.to/austriasoftwaroftwaredeveloper/best-mcp-servers-2026-10-worth-installing-tested-4l2f
  - https://registry.modelcontextprotocol.io/


## 15 Nov 05:36 · MCP สายฐานข้อมูล/ข้อมูล
- Around 150 stars, Apache-2.0, and the current release (v1.3.0) dates from <strong>July 2026</strong>. Verdict: the access model is the reason to run it. Distinct agent identity, on
- The best MCP servers for databases in 2026 are <strong>Postgres MCP Pro for self-hosted Postgres, the Supabase MCP for Supabase-hosted Postgres, and SQLite for local prototyping</s
- Snowflake&#x27;s server has no lineage or run history tool. BigQuery&#x27;s remote server has metadata and SQL only. <strong>MCP Toolbox is the best warehouse-side option here, bec
- A data warehouse MCP server is ... SQL — rather than as a database connection. <strong>BigQuery, Databricks, Snowflake, Redshift and Microsoft Fabric all publish one in 2026</stron
**แหล่ง:**
  - https://www.bytebase.com/blog/top-open-source-postgres-mcp-servers/
  - https://top-mcps.com/top-mcps-for-databases
  - https://weld.app/blog/mcp-servers-data-warehouse
