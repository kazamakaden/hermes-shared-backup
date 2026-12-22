# Team research pipeline on Kamin's VPS (research.py + NotebookLM + output gate)

The repo rules (AGENTS.md) require three stages for every research piece: >=3 web sources,
then NotebookLM reads/checks them, then the report is written by `bin/research.py` with both
citations. This file is the concrete, verified run of that pipeline.

## Path and SSH facts that shape every call

- Sandbox `/shared` **is** host `/root/hermes_shared`. Write brief/digest there, read the report back there.
- Engine keys (GEMINI/GROQ/DEEPSEEK) live in the **host** `/root/.hermes/.env`, so `research.py` and `nlm.sh`
  must run on the host: `ssh -i /root/.ssh/id_ed25519_full root@172.17.0.1`.
- The chain in `research.py` is gemini (free daily quota) -> groq; a 429 on gemini must not abort the run.

## Sequence

1. **Search 4 ways in parallel** before writing anything: (a) official press release / standards body,
   (b) an independent census/audit that counts real deployments, (c) a survey with a sample size, (d) the
   use-case breakdown. Then `web_extract` 2-3 of those URLs to confirm the headline numbers verbatim.
2. **Write two files into `/shared/tmp/`**: `<topic>_brief.md` (the question, the 3-4 things to answer)
   and `<topic>_digest.md` (every claim with its URL on the same line, grouped A/B/C/D, closing section E for
   contradictions and unverified items). The digest is the only thing the report writer may use — put a number
   in it only if a source on that line states it, and say explicitly which numbers are self-reported or floors.
3. **Write the report on the host**:
   ```bash
   ssh -i /root/.ssh/id_ed25519_full root@172.17.0.1 \
     'cd /root/hermes_shared && python3 bin/research.py tmp/<brief>.md tmp/<digest>.md out/<name>.md'
   # -> report: out/<name>.md (engine=gemini, N chars, M lines)
   ```
   Give the ssh call a 300 s timeout and tail the last lines; the engine that answered is printed.
4. **NotebookLM grounding check** (one notebook, 3 primary URLs, one question you already know the answer to):
   ```bash
   bash bin/nlm.sh create "<title>"            # id appears in the tip line (or use --json)
   bash bin/nlm.sh source add -n <id> --type url "<url>"   # repeat for 3 sources
   bash bin/nlm.sh source list -n <id>          # every row must be "ready"
   bash bin/nlm.sh ask -n <id> "<question with bracketed-citation answer expected>"
   ```
   `-n <id>` works on each subcommand, so `use` is optional. A useful check is the negative one — ask whether
   the sources publish a figure that the report says does not exist; a cited "no figure published" confirms both.
5. **Gate before delivering.** Extract every number from the report body and feed it to the checker:
   ```bash
   python3 /shared/bin/check_output.py --file /shared/out/<name>.md --nums "<space-separated numbers>"
   ```
   Must print `PASS`. Numbers are taken from the text including thousands separators, so strip commas.
   Three failure modes the gate reports by name — fix the text, never widen `--nums` to hide them:
   - `comparative claim: 'ที่สุด'|'ดีกว่า'|'เร็วขึ้น'|'การันตี'|'คุ้มค่า'|'100%'` — the checker bans
     unbacked superlatives anywhere in the body (headings included, e.g. "Creator: เล็กดีกว่าใหญ่").
     Replace with the two numbers side by side ("trust 69% vs 22%") — the gate is enforcing the
     house rule that comparisons must carry a figure.
   - `foreign script` — CJK/Korean/Cyrillic characters the writer LLM slips into Thai prose (研究, 점)
     pass a human read and fail the gate; grep the report for them before calling the gate.
   - `number not allowed` with an odd token like `3,202` — a comma-separated `--nums` list is parsed
     with thousands separators, so `...,1,3,20261221...` collapses into 3,202 and the real numbers go
     missing. Pass the allow-list **space-separated**, and avoid thousands separators in the text itself
     (write `1,500` as `1500` or "1.5 พัน").
   Batch-check with the numbers scraped from the file instead of typing them by hand:
   ```bash
   python3 - <<'EOF'
   import re, subprocess
   p = 'out/<name>.md'; t = open(p, encoding='utf-8').read()
   nums = sorted(set(n.replace(',', '') for n in re.findall(r'(?<![\d.])\d+(?:[.,]\d+)*(?![\d.])', t)))
   print(subprocess.run(['python3', 'bin/check_output.py', '--file', p, '--nums', ' '.join(nums)], capture_output=True, text=True).stdout)
   EOF
   ```
   The same `--nums` rule applies to any chat reply that quotes figures.
6. **Deliver short.** Thai summary of ~6 lines: the 3-4 headline numbers with their base, one caveat line
   (self-reported / no deployment count), then `MEDIA:/shared/out/<name>.md`. Do not paste the report in chat.

## Follow-up questions on the same report

- Reuse the digest for anything already sourced; add 1-2 searches only for the new angle.
- **A new chat-level question (marketing plan, "what's trending", "do people still pay for X")** does not
  need the brief/digest/research.py run: 2 parallel searches (one for the demand-side numbers — revenue,
  payer share, price paid; one for what is actually consumed — view/subscriber counts and counter-evidence),
  then write `/shared/out/<topic>.md` by hand with a `## แหล่งอ้างอิง` list, gate it with the scraped-number
  snippet above, and deliver ~6 Thai bullets plus `MEDIA:`. When a reply says "all the details are in the
  file", gate the chat text too — the bullets quote numbers.
- "What % of the world ..." style follow-ups have no direct survey: build a funnel in code from the measured
  layers (all AI users -> tried an agent -> uses one regularly -> pays -> runs agents weekly), print each
  layer's share of world population, and label the product of two layers as an inference.
- Gate the chat reply text too when it carries numbers (`check_output.py "<text>" --nums "..."`).
- The gate reads the whole file including headings, so a superlative in a section title ("Creator: bigger is
  better") fails the same as one in a bullet — rewrite the heading to carry both numbers instead.

## Pitfalls

- Writing the digest from memory instead of pasting the source line: the report writer cannot tell a guess
  from a cited figure, and the gate only checks that a number exists somewhere in `--nums`.
- Forgetting `--type url` on `source add`: a URL string can be ingested as inline text.
- Treating a vendor's "N+ supporting organizations" as adoption: it is self-reported and counts no traffic;
  pair it with a provider census or repo count and say which base each number has.
