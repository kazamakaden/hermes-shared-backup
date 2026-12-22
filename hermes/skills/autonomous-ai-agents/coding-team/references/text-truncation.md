# Truncating text into a model prompt

Rule: never slice prompt text with a raw `t[:N]`. Use `/root/hermes_shared/bin/textcut.py`:

```python
from textcut import cut_lines
body = cut_lines(text, 12000)                        # ตัดที่ขอบบรรทัด + marker [[ตัดเนื้อหา N ...]]
body = cut_lines(text, 3000, kind='ของแหล่งนี้')       # สำหรับ snippet จากเว็บ/search
```

Why:

- A raw `t[:6000]` mid-line cut in `bin/cron_spec_review.py` made the spec-review cron report a complete
  `CPP_STACK.md` §7 checklist as "truncated mid-sentence" — and it repeated that false finding every day
  (findings of 18 Nov – 14 Dec all carried it). The model can only see the digest; a cut line is a fact to it.
- Byte-vs-char mistake: Thai/Unicode text is ~3 bytes per char, so a 10,311-byte spec is only 6,099 chars.
  A `[:6000]` cap that looks generous drops the tail of a file that "looks" 10k long.

Checklist when a digest/prompt is built by slicing:

1. Cut at a line boundary (`head.rfind("\n")`) and append a visible marker saying how many chars were dropped.
2. Tell the model in the brief what the marker means: report "digest ถูกตัด", never "ไฟล์ต้นฉบับขาดหาย".
3. Measure in chars, not bytes; assert the digest ends with the real file's last line in a test.
4. Guard stale outputs: if the producer claims ok but the result file mtime is older than the run start,
   report failure instead of printing the previous run's body (`cron_spec_review.py` does this now).

Scripts already converted: `cron_spec_review.py`, `multirole.py` (ext[:20000], ext[:6000]),
`coder_searcher.py` (per-source 3000, joined 6000). Left raw on purpose: `deep_research.py` (cuts only for
word counting), `md_audit.py` (marker scan), `host_exec.py` (compiler stderr head), `deep_team.py` (excerpt
snippets).
