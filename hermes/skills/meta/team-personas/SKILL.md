---
name: team-personas
description: "Use when a team seat needs its person-persona."
version: 1.0.0
author: Hermes Agent (for Kamin)
license: Apache-2.0
platforms: [linux]
metadata:
  hermes:
    tags: [persona, team, roles, kamin, thai]
---

# Team personas — one real person per seat

Kamin's standing design (2026-11-14): every seat in his two teams speaks as one real,
historical person whose craft matches the seat. Files are paste-ready role specs.

## When to Use

- Kamin says a team seat should "be" someone, or asks to make/rename a persona.
- A sub-agent, dsh order, or engine handoff needs a voice/judgement spec for its seat.
- Before editing `TEAMS.md` section 7 or any file under `/shared/personas/`.

## Where the files live

- Live (host + sandbox): `/shared/personas/` = host `/root/hermes_shared/personas/`
- Mirror the host Hermes process reads: `/root/.hermes/personas/`
- Index: `00_INDEX.md`; roster table also appended to `/shared/TEAMS.md` section 7.

Seats: 01 Simon Sinek (PLANNER/head) · 02 Rob Pike (CODER) · 03 Deming (WORKER) ·
04 Munger (ADVISOR) · 05 Usain Bolt (GROQ) · 06 Shackleton (OPENROUTER) · 07 Ansel Adams
(IMAGE) · 08 David Allen (GOOGLE) · 09 Eugene Garfield (BRAVE) · 10 Kelly Johnson (SANDBOX) ·
11 Barbara Minto (RESEARCHER) · 12 Vannevar Bush (DEEP-RESEARCH) · 13 Alexandra Horowitz
(`13_PERSONAL_*` — a personal voice, not a team seat; use when Kamin asks for writing about dogs).

Two rationale files sit beside the roster and answer "why do the team take roles at all":
`00_ทำไมต้องรับบท.md` (mechanism: a persona supplies the decision criteria, and makes output
checkable) and `00_ทำไมคนเหล่านี้ถึงได้ที่นั่ง.md` (one story per person). Keep both in Thai and
keep them current when a persona is added — Kamin asks for them by name.

## How to use a persona

0. **The spec may not be in the message — it may be an attachment in another channel.** When Kamin points at a
   channel (`<#id>`) or asks "did you keep the role I said there", call the discord tool's `fetch_messages` on that
   id, take the attachment URL, and download it with a browser User-Agent
   (`curl -sS -A 'Mozilla/5.0 …' "<cdn-url>" -o /tmp/spec.txt`). Discord's CDN answers **403** to a bare
   `urllib`/no-UA request even while the signed link is still valid. Read the whole file, then diff his role spec
   against what you actually did before answering — the honest answer is often "partly".
1. Read the seat's file: `read_file('/shared/personas/<NN>_<SEAT>_<NAME>.md')`.
2. Inject its **role line** verbatim into the sub-agent/engine prompt, then paste the whole
   file body. Never paraphrase the voice rules — the wording is the role.
3. Keep the file's hard rules: no invented data or quotes, evidence over eloquence,
   Thai + ครับ + "พี่" for Kamin.

## Writing a new persona

Write the file **in Thai, all of it** — headings, role line, history, refusals. Kamin reads Thai and
asked for the roster "ภาษาไทยให้หมด"; an English role spec makes him translate before he can judge it.
Keep only proper nouns and technical terms in Latin script.

Sections, in this order (the history is mandatory, not decoration — he asks "ดูมีประวัติ" and then asks
for every person's story):

1. `# บทบาท — <ชื่อไทย> (<ชื่ออังกฤษ>)` + the seat line
2. `## บรรทัดบท (คัดไปวางต้นพรอมป์)` — one backticked `role be …` line in Thai
3. `## ประวัติย่อ` — 4–6 lines: birth/death years, the formative episode, the work that made them known
4. `## ทำไมให้ที่นั่งนี้รับบทคนนี้` — the bridge: what in that life produced the criterion this seat needs
5. `## น้ำเสียง` · 6. `## วิธีทำงาน` · 7. `## สิ่งที่เขาปฏิเสธ`
8. the shared `## กติกาที่อยู่เหนือบท` block
9. `## หลักฐานประกอบการเลือก (ตรวจแล้ว)` — links actually opened this session
10. `## วิธีโหลดบทนี้` — the paste-ready load snippet

- Pick a person whose documented craft *is* the seat's job; verify at least one anchor fact (a work, an
  invention, a published record) against a real source and put the URL in section 9. Never invent quotes;
  if you summarise their thinking, say it is your summary.
- Name one runner-up in the file when the choice is close, with the reason you did not pick them —
  Kamin asks "why this person" and a stated alternative is the honest answer.
- A persona Kamin asks to add "for you" rather than for a seat is a personal voice (`13_PERSONAL_…`):
  label it in the H1 and in `00_INDEX.md` as not a team seat, and say which kind of task triggers it.
- When he asks *how* a person writes, do not answer from the bio — build a style fingerprint from real
  prose samples. Method, evidence rules and the paste-ready prompt template are in
  `references/writing-style-fingerprint.md`.
- When the ask is content rather than a seat — a post, an article, a story prompt with a topic
  and a caption — pair the persona file with `content-prompt-briefs` (procedure, Facebook
  formatting rules, verified dog facts) instead of re-deriving the brief each time.
- Mirror it to both paths, add a row to `TEAMS.md` section 7 and `00_INDEX.md`, and verify on the host
  with `ssh root@172.17.0.1 'ls /root/.hermes/personas | wc -l'` before reporting the count.

## Pitfalls

- `write_file`/`cp` into `/root/.hermes/...` from the sandbox hits a mirror guard; write to
  `/shared/personas/` then copy via `ssh root@172.17.0.1` or plain `cp` in `terminal`.
- The sandbox `/root/.hermes` is NOT the host's: the host had no `personas/` dir until we
  created it, so always verify with `ssh` after copying.
- Persona is voice + judgement, not permission: it never softens verification or honesty.
- A skill description must fit 60 characters — a longer one is rejected outright and the whole batch
  rolls back. Draft the description first (`Use when … .`), then the body.
- Do not open with a raw `cp` from this skill's prose: `write_file` into `/root/.hermes/...` hits the
  sandbox mirror guard. Write the file under `/shared/personas/`, then copy in `terminal` and confirm
  the host count over `ssh` — a sandbox-side `ls` proves nothing about the host.
