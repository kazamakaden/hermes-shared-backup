# Roster, per-seat identity files, and "go greet the whole team"

Use when Kamin asks *who is who*, how many agents the stack has, tells you to greet every seat, or tells you to
make the roster global / always-on. Everything here was measured on the host, not copied from docs.

## 1) The count, and why the number always looks off by one

The registry (`personas/00_INDEX.md`) has **14 entries** and that is the number Kamin quotes. Say it in this shape:

- **14 บท = 13 ที่นั่งทีมจริง + 1 บทที่ไม่นับเป็นที่นั่งทีม** (Alexandra Horowitz — dog-writing persona).
- The ops split is TEAM CODING 10 + TEAM RESEARCH 3, but **PLANNER appears in both squads**, so unique original seats =
  12 (10 + 3 − 1 shared); **WRITER** was lifted out of PLANNER's voice stack into a seat of its own, making 13. Quote
  the subtraction and the addition or the numbers look contradictory.
- A voice inside PLANNER (once Sinek/Halbert/Ogilvy were stacked) is **not** a seat. When Kamin says "give X to a second
  agent", move the persona to its own seat row, give it an engine + dispatch path, and archive the superseded combined
  canon file — otherwise two canon files disagree within a week.
- PERSONAL has no engine bound to it — it borrows whichever engine is free, so it cannot be scored as a seat.
- DEEP-RESEARCH is the only seat with no delivered output: `429 ... free_tier_requests, limit: 0`. Measure it once
  per reporting round (one `curl`, never a retry loop) so the "blocked" claim is a fresh fact, not a memory.

## 2) Greet each seat in its own persona

Each persona file carries one backticked role line. Extract it mechanically — hand-copying Thai role lines is how
invitations end up addressed to the wrong seat:

```python
m = re.search(r"`(role be [^`]+)`", persona_text)   # personas/<NN>_<SEAT>*.md
```

Build one order per seat (`orders/hello_<seat>.md`) containing: the owner's greeting quoted verbatim, the seat's
role line, and a fixed 3-line reply shape (`ชื่อ:` / `บทบาท:` / `ทักทาย Kamin:`), no code, max 4 lines. A fixed shape
is what makes the answers greppable and attachable to a card later.

Run them in parallel on the **host**, one ssh call per group of engines:

```bash
(timeout 200 bash bin/handoff.sh gemini     orders/hello_coder.md      /tmp > /tmp/hi/coder.txt 2>&1) &
(timeout 150 bash bin/handoff.sh groq       orders/hello_groq.md       /tmp > /tmp/hi/groq.txt 2>&1) &
(timeout 400 bash bin/handoff.sh dsh        orders/hello_worker.md     /tmp > /tmp/hi/worker.txt 2>&1) &
(timeout 400 bash bin/handoff.sh dsh-pro    orders/hello_advisor.md    /tmp > /tmp/hi/advisor.txt 2>&1) &
wait
```

Sending all five to Gemini's seat wastes the 20/day free tier — put PERSONAL and any identity test on `groq`.

## 3) Non-LLM seats are greeted by working, not by talking

IMAGE, GOOGLE, BRAVE, SANDBOX (and GOOGLE's second account) have no text engine. Asking them "who are you" proves
nothing. Give each one real work and keep the output as its evidence:

| Seat | One-shot probe | Evidence to quote |
|---|---|---|
| IMAGE | `python3 bin/imagen.py "<tone prompt>" images/hello.jpg 512` | byte size + `file` magic (JPEG even with .jpg/.png confusion) |
| GOOGLE | `bash bin/g.sh calendar list` | a real event summary + TZID timestamp |
| BRAVE | `curl -sS "https://api.search.brave.com/res/v1/web/search?q=hello%20team&count=2" -H "X-Subscription-Token: $BRAVE_API_KEY"` | HTTP 200 + result count |
| SANDBOX | `docker run --rm --network none alpine:latest sh -c "echo hello from SANDBOX $(uname -m)"` | the printed line (proves isolation + arch) |

## 4) Let RESEARCHER verify the roster instead of asserting it

You can turn the count question into a genuine research job at $0 extra: build a digest from the system's own docs
and let `research.py` answer it.

```bash
{ echo "===== TEAMS.md ====="; cat TEAMS.md; echo; echo "===== personas/00_INDEX.md ====="; cat personas/00_INDEX.md; } \
  > research/<slug>.digest.md
python3 bin/research.py research/<slug>.brief.md research/<slug>.digest.md research/<slug>.report.md
```

Brief must demand citations to the digest ("ตาม TEAMS.md", "ตาม 00_INDEX.md") and forbid inventing numbers. A good
report then states the 12+1 split and flags contradictions it found (duplicate `# 6)` headings, seats missing from
one doc) — that is independent confirmation rather than a self-report.

## 5) One .md per seat, generated from the raw logs

Layout: `agents/<NN>_<SEAT>.md` — table (seat, real person, duty, engine, role line, status), then the raw reply in a
fenced block, then the seat's rules, then links to the persona file and log dir.

- Take the reply from the **last** line that starts with `ชื่อ:` — dsh and dsh-pro print a `dsh: reasoning:` block first,
  so the first match is chain-of-thought, not the answer.
- Include the `--- exit=<n> log=<path>` trailer in the fenced block; it is the proof the seat actually ran.
- One generator script (`gen_agents.py`, kept in `/root/hermes_shared`) building every seat file from `/tmp` logs beats
  hand-writing them; rerun it after any new greeting round. When a seat is added or moved, it needs an entry in three
  places — the seat table in `TEAM_ROSTER.md`, its own `agents/<NN>_<SEAT>.md`, and the roster block in `AGENTS.md` —
  and the generator's `SEATS` list must be extended or the new seat silently vanishes from the batch.

## 6) Make the roster global ("main prompt every time")

Kamin's phrase for this is "set global who be who" / "main promt every time". Do all three, not one:

1. `TEAM_ROSTER.md` on the host = the canon: count paragraph, seat table, and a fenced **MAIN PROMPT** block he can
   paste anywhere.
2. Append that same compact block to **both** `/root/.hermes/AGENTS.md` and `/root/hermes_shared/AGENTS.md`, guarded so
   reruns are idempotent: `grep -q "WHO IS WHO" "$f" || cat /tmp/whoblock.md >> "$f"`. Hermes auto-loads AGENTS.md
   every turn, so this is what actually makes it always-on — a memory entry alone does not carry the table.
3. One compact memory line pointing at the roster path + the `14 = 13 + 1` split.

Keep the injected block around 1-1.5 KB (one line per seat + the trigger rule). It is paid for on every single turn;
full personas stay in `personas/` and are attached only when that seat is ordered.

## 7) Seat identity = the model name (Kamin's standing rule)

Kamin killed the person-name convention: a roster row must say which **model** does the work, because that is what
tells him whether the agent can actually help. Persona files are history, not identity.

Rename sweep (one pass, then verify — a partial sweep reads as a half-applied rule):

1. **Per-seat cards** `agents/<NN>_<SEAT>.md`: rewrite the H1 as `<original prefix> — <model>` (keep the `01 ·` / `H01 ·`
   prefix so the sort order survives), rename the table row `คนจริงที่รับบท` → `โมเดลที่ผูก`, and rewrite any
   `role be <Person> — …` line to `role = <SEAT> (<model>) — …`. A regex script over all cards beats hand edits; keep
   it in `bin/` so the next rename is one command.
2. **Central docs**: `TEAM_ROSTER.md` (drop the person column entirely — seat / duty / model / status), `AGENTS.md`
   (the always-loaded WHO IS WHO block), `APPOINTMENTS.md` and every root `*.md` that names a seat.
3. **Archive, don't delete**: `personas/` stays as the historical library; banner any doc that explains the old voice
   stack with `> **SUPERSEDED <date>** — เลิกใช้ชื่อคนเป็นชื่อบท ใช้ชื่อโมเดล | canon TEAM_ROSTER.md`.
4. **Verify with a name grep, not by eye**: `grep -rloE "Ogilvy|Sinek|Halbert|Deming|Munger|Minto|Pike|…" agents/ *.md`
   must return nothing outside `personas/`. Repeat the sweep for the names your first pass missed — a token map that
   only covered the obvious four names leaves the rest live.

Row shape that survives: `| 03 | WORKER | งานเยอะ/ซ้ำ | groq/gpt-oss-120b | ✅ |` — and dead seats carry a status word,
not a name, so the gap is visible: `06 OPENROUTER — RETIRED (fired: rework on every job)`, `12 DEEP-RESEARCH — BLOCKED
(free tier limit 0)`. A retired seat needs no replacement hire; name the surviving engine that absorbed its work.

When the engine changes underneath a head, say so in the same pass (`H01 HEAD LEADER — gemini(research.py)` after the
paid seat behind it went dark). A charter that still names the old engine plus a roster that names a new one is how a
fired seat quietly returns.

## 8) Publishing the batch

- **Discord accepts at most 10 attachments per message.** 13 seat files + roster + report + transcript + image does not
  fit in one call: batch as roster+report, then transcript+image+agents 01-05, then 06-13.
- Caption each message in Python → `payload_json=</tmp/cap.json;type=application/json` next to `files[N]=@path`.
- **Read every message back immediately after posting it** (`GET /channels/<id>/messages/<msg_id>`), not in one sweep
  at the end. A long publish easily runs out of tool iterations, and then the batch is delivered but unverified —
  report that gap plainly rather than implying confirmation.
- Never report a byte size you did not read back; Discord may store a re-encoded size (46.5 KB on disk → 45,838 B in
  the attachment object).
