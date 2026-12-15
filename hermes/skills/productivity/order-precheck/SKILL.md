---
name: order-precheck
description: Use when validating an ORDER before dispatch.
version: 1.0.0
author: Agent Ka
license: MIT
metadata:
  hermes:
    tags: [order, header, gate, quality]
    related_skills: [engine-failover, mcp-audit]
---

# Order Precheck

## When to Use

- Before sending any ORDER through `bin/handoff.sh` or `bin/route.sh`.
- When a previous ORDER came back malformed, over-long, or with invented numbers.
- When M3 (rework rate) rises above the 10% target.

An ORDER that fails its own gate wastes a whole model call. Check it locally first: the gates are cheap, the rework is not.

## Score before you think (บังคับ)

ห้ามส่ง ORDER ที่ยังไม่ได้ให้คะแนน — คิดก่อนทำงาน:

```
python3 /shared/bin/order_score.py <order.md>
```

เกรด: **A (≥85) ส่งได้** · B (70–84) ส่งได้แต่แก้ตามจุดที่บอก · C (50–69) แก้ก่อน · D (<50) ห้ามส่ง (exit 6)

The score is a gate, not a suggestion: a D-grade ORDER never reaches an engine, and a B must have its listed fixes applied first. Scoring costs one second; a bad ORDER costs a full model call plus rework.

## Checks (all must pass before `handoff.sh`)

1. **Required fields present:** `ORDER/TYPE/TO/JOB/DONE/FORMAT/REPORT`. Missing `JOB`, `DONE`, `FORMAT` or `REPORT` means do not start.
2. **Header limits:** run `python3 /shared/bin/check_header.py <order.md>` — every header field ≤ 50 characters.
   The checker grades **only the top block, down to the first blank line**; everything after it is body and may be long.
   That split exists because "≤50 chars per field" and "DONE must be measurable" contradict each other: a real DONE
   (five clauses, exit codes, output shape) runs 300+ chars and no order could ever pass both. So the header carries a
   one-line summary per field and the body carries `## FACTS`, `## DONE (ละเอียด)`, `## CAP`, `## EVIDENCE`.
2b. **One gate to run:** `python3 /shared/bin/dispatch_gate.py orders/<name>.md` (header PASS + score ≥70, exit 0/1,
   appends `growth/dispatch.jsonl`). Do not hand-run the pieces and interpret; the combined gate is the dispatch decision.
2c. **Every ORDER carries a `## PROGRAM` section, not just a header** (`python3 /shared/bin/check_order_std.py <order.md>`).
   Below the six-field header block, the body must hold `STEPS:` · `FILES:` · `DONE:` · `ROLLBACK:` — each with text after
   the colon. Header alone says *what*; PROGRAM says *how far the worker may go and how to undo it*. Copy
   `orders/_TEMPLATE.md` rather than writing from scratch. `route.sh` runs this check on every dispatch and only warns by
   default; `STRICT_ORDER=1` turns the warning into `exit 9`. Template and checker are also worth running when the caller
   says "order or something" without naming a format — the answer is this shape, every time.
3. **Measurable DONE:** `DONE` must state a countable outcome (N items, N lines, exit 0), not "ตอบให้ดี".
4. **FORMAT has an example or a hard limit:** "3 บรรทัด ขึ้นต้น 1) 2) 3)" beats "อธิบายละเอียด". Put FORMAT early and repeat it at the end.
5. **FACTS carry the numbers** the model may use. Anything not in FACTS must be treated as forbidden — say so in `CAP`.
6. **CAP names the forbidden moves** (no new numbers, no comparisons, no tables, no foreign-script words).
7. **Output gate:** after the answer, `python3 /shared/bin/check_output.py --file <output> --nums <allowed>`. FAIL means do not deliver.

## Rules

- **`order_score.py` only sees `^[A-Z_]{2,12}:` header lines.** A `## FACTS` / `## CAP` body section is invisible to it, so an
  order with rich body detail still loses the FACTS-numbers and CAP-prohibition points and stalls below the 70 threshold.
  Keep short `FACTS:` and `CAP:` lines inside the header block and expand them in the body. Symptom: header PASS, score
  stuck at 75 with "FACTS ไม่มีตัวเลข" while the body plainly lists facts.
- **Replay past orders before blaming the writer.** Retro-run old orders through the gates: when the rules contradict each
  other, nearly every historical order fails, and the rework rate is explained by un-gated dispatch rather than by model
  quality (a replay of five shipped orders passed zero of five, with the header check binding in four).
- **A bare `ORDER` heading is not the field.** Both gates look for `ORDER: <slug>`; a file that opens with the word
  `ORDER` on its own line fails with `ขาดช่อง ORDER` while every other field is present. Write a value (`ORDER: hello-seat`)
  as the first line — ad-hoc greeting/probe orders are the ones that trip this.
- **Parse header fields of length 2 or more.** `TO:` is two characters, so a `[A-Z_]{3,}` field regex reports a
  complete ORDER as missing fields and shaves points for nothing (a clean order read 86 with "ขาดฟิลด์: TO"). After any
  change to a scorer's parser, run it on a known-good order: it must land 90+, never 86.
- **Calibrate on orders that already ran, not only on crafted ones.** Retro-score the last few dispatches: the ones
  that caused rework must land B/C, a shipped-and-clean one A. Everything scoring A means the weights are too
  generous; a good order scoring C means the parser or a threshold is wrong.
- The scorer lives at `/root/hermes_shared/bin/order_score.py` on the host (what the team scripts see) and at
  `/shared/bin/order_score.py` from the sandbox — the sandbox path does not exist on the host, so cron and shell jobs
  must use the `/root/hermes_shared` form.
- Short free engines (groq/cf/cer/zai) obey FORMAT but invent facts; long orders make it worse. Keep the order under one page.
- A model that writes reasoning into the answer (dsh/dsh-pro) needs an explicit "ตอบเฉพาะ final answer" line.
- Never send an ORDER that asks for numbers not present in `FACTS` — that is how fabricated figures enter reports.
- **Dispatch through the report engine as `CODE_TASK:` or the ORDER is answered as a research report.**
  `research.py` appends its own fixed six-section instruction to every brief that lacks that marker, so an order asking
  for code, HTML or a three-line list comes back as "สรุปผู้บริหาร / ข้อค้นพบ / แหล่งอ้างอิง" and reads like the model
  ignored FORMAT. Prefix the brief with `CODE_TASK:` (it then sends brief + digest only, no house format), keep the
  order's own FORMAT block inside the brief, and extract the answer from the fenced block before scoring — a code
  block buried in a report body scores as zero.
- **A `## PROGRAM` without `ROLLBACK:` is an order that can strand the box.** Cheap engines happily edit files outside the
  stated scope when nothing names the limit; `FILES:` must list what may be touched and `ROLLBACK:` the command that
  restores it, because the reviewer will otherwise discover the damage after the fact with no undo path recorded.
- One ORDER = one measurable result.

## Auditing a whole backlog

When he asks "how many of our orders actually pass", or M3 looks wrong, audit every file instead of the last few:

```bash
cd /shared && for f in orders/*.md; do r=$(python3 bin/dispatch_gate.py "$f" 2>&1);
  echo "$(basename $f)|$(echo "$r" | tail -1)|$(echo "$r" | grep -o 'score [0-9]*/100' | head -1)"; done > /tmp/audit.txt
```

- **Do not add `--quiet` to the audit loop.** Quiet mode prints nothing on failure, so every row lands empty, `grep -c FAIL`
  returns zero, and the backlog reads clean while 57 of 81 files are failing. Capture the trailing verdict line plus the
  score line, then tally in awk.
- **Bucket the failures by score; they need different fixes.** ~15–20/100 is an ORDER with no header block at all (prompt
  files, templates, ad-hoc probes), 61–66 is thin/missing fields, and 75–91 is a header-only failure — the last bucket is
  the cheap win because the content is already good.
- **Fix a header-only failure by demoting text, never by deleting it.** Move the long `JOB`/`DONE`/`FORMAT` prose into a
  `## DONE (ละเอียด)` line in the body, keep a ≤50-char summary in the header, add `ORDER: <slug>` and `REPORT:` if the
  file predates them, then re-run `dispatch_gate.py` — three orders went from FAIL to PASS that way with no content lost.
- **Report both sides of the number** (24/81 → 28/81) and leave the rest in place. Archiving the failing files to lift the
  rate is metric laundering; a backlog number is only useful if it still counts the same files.

## Delivering through the number gate

`check_output.py --file … --nums …` fails on three classes of number that are not fabrication, and widening the
whitelist to silence them lets the real ones through. Fix the text first, in this order:

1. **Derived or rounded numbers** — `23` inside `23–24.5s` when the source says `23.6`. Rewrite the range to the measured values; do not whitelist the truncation.
2. **The ORDER's own slug digits** — `01`, `02` from `groq-key-01`. These are legitimate; seed the whitelist with the slug's digits and `0`–`9` before running the gate.
3. **Numbers the model invented as advice** — "run a health check every 30 minutes", "95% pass rate". That is exactly the fabricated-claim class: delete it or turn it into words (`ตามรอบเวลาที่กำหนด`); never whitelist it.

**Quote the allow-list as ONE argument, and separate values with SPACES, not commas.** Bare tokens (`--nums 1.6.0 0.2.4`)
fail with `unrecognized arguments` and read like a content failure — the list must be quoted. But a comma list is also wrong:
`check_output.py` re-tokenises any `N,NNN` pair as a single thousands group, so `"23,100,331"` collapses to `23100,331` and
the `23` and `100` you passed still FAIL. Working shape: `--nums "1.6.0 0.2.4 11"`.
Build it from the draft only *after* every number is traced to its source:
`--nums "$(grep -oE '[0-9]+(\.[0-9]+)?' draft.md | sort -u | tr '\n' ' ')"`. Done before tracing, that command turns the gate
into a rubber stamp — it is the number-verification step that makes the run honest, not the gate.

**A slash-joined figure can FAIL with both halves whitelisted.** `ตรวจ VAT 7/107` reported `number not allowed: 7` and
`107` even though `7,107` were in the list, and passed once the prose became `ตรวจ VAT`. Do not debug the gate's
tokenizer mid-delivery: state the concept in words and keep numerals for values that carry evidence.

Superlatives are the other recurring FAIL — `ที่สุด` in a heading the model wrote itself. Run a sanitizer over the
draft before the gate (`ถูกที่สุด→ราคาต่ำ`, `ดีที่สุด→ดี`, drop a bare `ที่สุด`) so the rule stays "no comparative claim
without a number" instead of degrading into "no gate".

Whitelist that matches the rule: numbers found in the digest/evidence files, the ORDER slug digits, `0`–`9`, and the
year. Anything else is a finding, not a nuisance. Two rewrites plus a sanitize pass take under a minute and keep the
deliverable honest; loosening the whitelist once makes every later report pass regardless of content.

**A gate command can be blocked by the artifact it inspects.** A safety hook that scans the command line *and the
files it references* refuses the whole run when the document you are gating quotes a destructive or service-restart
command — even though the command is only an instruction for the user. Symptom: `critic_run.py <file>` or
`deliver.sh <file>` returns a block message instead of a verdict. Rewrite the artifact to describe the step
(`systemctl --user` against the gateway service, verb spelled out) rather than quoting the literal command, then
re-run — do not try to work around the hook.

## Output

`PASS` or `FAIL: <field>` with the one-line fix. Log every dispatch with `bin/order_log.py` so M3 stays real.
