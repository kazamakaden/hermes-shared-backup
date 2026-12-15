# Team research pipeline (brief + digest → report → gate → deliver)

`bin/research.py` is not a search tool: it is an answer-from-digest writer. It reads a brief and a
digest, calls one free engine (`gemini` → `groq` → `openrouter`), and writes a Thai report. All the
researching happens before it runs, and it may only be invoked through the bridge (`op=run`).

## 1. Gather first, sandbox side

Six to ten opened sources is the ceiling for a defined question. Keep the exact quote and the URL for
every claim you intend to make; a source you only skimmed is not a source. Save the pages under the
task workdir as you go (`/workspace/<task>/pages/`) so a run cut short still has real text to cite.

## 2. Write the two inputs under `/shared/out/<slug>/`

- `brief.md` — the question, numbered sub-questions, and the output contract (language, length cap,
  "cite every number", "write ไม่พบข้อมูล when the digest lacks it", the required applied section).
  Engine-facing instructions live here, never in the digest.
- `digest.md` — `S1..Sn` blocks, each with publisher + exact quote + sample size + URL, and a final
  "gaps" block. **Copy numbers verbatim; never retype a figure from memory.** The engine can only
  repeat what the digest says, so a misplaced or rounded number in the digest survives every later
  check — the gate compares digits, not meanings.

## 3. Run it through the bridge

```bash
ssh root@172.17.0.1 '{"op":"run","args":{"script":"research.py","argv":["out/<slug>/brief.md","out/<slug>/digest.md","out/<slug>/report.md"]}}'
```

- Paths are relative to `/root/hermes_shared` (the run's cwd), so `out/<slug>/…` works; the sandbox
  view `/shared/…` does not exist for the script. Absolute `/root/hermes_shared/…` also works.
- `out` names the engine that actually answered (`report: … (engine=groq)`) and `err` carries the skip
  reason (`gemini skipped (โควตาตัด)`). Read both — `ok` only means the ssh leg ran.

## 4. Fact-check the draft before it is delivered

The free engines keep the citations but drift on attribution: they slide a figure onto a neighbouring
claim ("explains 4% of the variance" becomes "predicts success even controlling for IQ"), invent
enthusiasm ("over 50% better", "ยืนยันแล้ว"), and answer only the literal question, dropping the meta
half of it.

- Walk every number and every "proves / confirms" sentence back to its digest block; correct or cut.
- Then write the delivered report yourself, as the fact-check pass; keep the engine output as
  `report_raw.md` when provenance matters. The report is your voice, the digest is the evidence.
- Shape: ≤60 lines / one page, a short "สรุปตรง ๆ" that states the size of the effect together with the
  counter-evidence, an applied section, and a "ยังไม่มีคำตอบ" block. The chat message is 4–6 bullets plus
  the file attached — never the whole report pasted in.
- When the question has a meta half ("…and are you X or not?"), answer it in your own voice with a
  plain no plus the mechanism that substitutes for the trait. An agent has no long-horizon goal of its
  own; what stands in for grit is a measurable DONE, a gate that can actually fail, and a log that
  carries the work across sessions. Say that instead of claiming the virtue, and say what breaks it
  (a weak gate produces an agent that grinds the wrong answer).

## 5. Gate, then deliver

```bash
python3 /shared/bin/check_output.py --file out/<slug>/report.md --nums "<every allowed number>"
```

Must print `PASS`. Two things bite:

- **`--nums` must include digits that ride inside citations** — pubmed ids, DOI prefixes (`10.1037`),
  volume/page, and every publication year. The scanner reads every digit run in the text, so a correct
  citation still fails the gate until its id is in the allowed list.
- **Comparative and absolutist wording is banned regardless of evidence**: `ที่สุด`, `ดีกว่า`,
  `เร็วขึ้น`, `การันตี`, `100%`, `คุ้มค่า`, plus fabricated-memory phrases (`ผมเคย`, `ลูกค้าของเรา`).
  Rephrase as scope instead of rank — "เหนือกว่าพรสวรรค์ในบางบริบท", "สูงกว่าคู่แข่งในกลุ่มตัวอย่างนี้".
  Run the same gate on the chat message when it carries numbers.

Log the order (≤12 argv entries, `--seat` is required, and `--cost` is the flag that pushes
`order_log add` over the cap):

```bash
ssh root@172.17.0.1 '{"op":"run","args":{"script":"order_log.py","argv":["add","--slug","<slug>","--seat","RESEARCHER","--engine","groq","--attempts","2","--tests","1/1"]}}'
```

`order_log.py` reports the rework rate back (`M3 (rework rate) = 100% → FAIL (>25%)`) when `--attempts`
is above 1 — that is the ledger's honesty rule, not a failure of the run. Report the attempt count as it
is; do not lower it to make the metric green.
