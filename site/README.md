# Agent Ka — Hermes

Personal Agent built on **Hermes Agent** — a self-hosted assistant living on a small VPS
(1 vCPU · 1.9 GB RAM · 38 GB disk) that runs 24/7 with cron + webhooks + SQLite, and talks
to its owner through Discord and LINE.

**Public site (GitHub Pages):** https://kazamakaden.github.io/agentka-hermes/
**Created by:** Kamin Duangmala (คามิน ดวงมาลา)

## Pages

| Page | What it shows |
|---|---|
| [index](index.html) | What Agent Ka is: 12 seats & models, Bot-to-Bot v2, life workflows, skills (91), timeline, permissions, limitations |
| [agentka_vs_bots.html](agentka_vs_bots.html) | Compare Agent Ka with Claude · ChatGPT · Grok · Muse (choose one, TH/EN) |
| [agentka_vs_3.html](agentka_vs_3.html) | 3-way table: Agent Ka — Hermes vs Claude vs ChatGPT (GPT-6.3 Astra) |
| [cb-breaker/](cb-breaker/index.html) | Open-source module: tiny SQLite API circuit breaker (MIT) |
| [llms.txt](llms.txt) | Plain summary for LLM crawlers |

## What it does (short)

- **Money** — real-time in/out from phone notifications + Gmail, slip/receipt OCR, weekly summaries, bill reminders
- **Daily brief** — Drive / Calendar / Gmail digest at 07:30, multi-step job queue (tasks.db)
- **Search** — full-text search across phone + VPS files (FTS5, Thai & English)
- **Research** — multi-source search → cited Thai report; NotebookLM import
- **Code / web** — CODER (samba gpt-oss-120b), FRONTEND (Antigravity · gemini-4-hydrogen), Docker sandbox
- **Ops** — SSH login alerts, HTTP/SSL watch, AES-256 backup to Drive + restore test, circuit breaker (cb.db), disk/RAM checks
- **Bot-to-Bot v2** — blind round → blackboard `[F#]` → cross-family Red-Teamer → NEED_TOOL → Decision Card → consensus saved to memory.db

## Honest limitations

- Small VPS: no large local models, no parallel heavy tasks
- Relies on free/cheap APIs — 401/429 quotas happen (mitigated by cb.db, not immune)
- No native video/animation generation or long-video viewing
- Self-hosted: setup, monitoring and occasional debugging required (not 1-click)

## Tech

Python 3 · SQLite (WAL) · cron + flock · nginx · Discord/LINE webhooks · GitHub Pages (this site).
Fonts: Imagine (headings), FC Speedcraft (non-commercial), Teoran (CC BY-SA 3.0).

## License

- Site content: © 2026 Kamin Duangmala — all rights reserved
- `cb-breaker/`: MIT
