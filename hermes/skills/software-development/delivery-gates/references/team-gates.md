# Kamin's team gates (check_output.py, check_header.py)

Scripts live in `/root/hermes_shared/bin` on the VPS = `/shared/bin` in the sandbox (same filesystem).
Both are hard gates: a FAIL means do not deliver.

## check_output.py — the prose gate

Three input forms, all equivalent: a quoted string, `--file <path>`, or stdin (`--file -`).

It fails on four classes:

| Class | What triggers it |
|---|---|
| Foreign script | CJK / Hangul / Cyrillic / Arabic / Hebrew / Greek / Armenian / accented-Latin chars |
| Comparative claim | `ที่สุด` `ดีกว่า` `เร็วขึ้น` `การันตี` `100%` `คุ้มค่า` |
| Fake experience | `ผมเคย` `ฉันเคย` `ลูกค้าของเรา` `หลายคนบอก` |
| Unlisted number | every `\d+(?:[.,]\d+)*` token not in `--nums` |

### Working recipe

1. Write the deliverable to a file first, then gate that file — the bytes you gate are the bytes you ship.
2. Build the allow-list from the real text, not from memory. Every digit token counts, including digits
   inside URLs and DOIs (`17547490`, `10.1037`, `0000102`, `000837`) and section numbers (`1.`, `2.`).
3. Pass them **space-separated** in one `--nums` string. Commas re-tokenise the list (`1,2017` → `1,201`
   + `7`), so numbers you did pass silently stay disallowed.
4. Iterate on the FAIL lines: each names one offending token; add it and re-run. Two or three rounds is
   normal, and cheaper than reasoning about which token was lost.
5. `canon()` strips commas and trailing zeros, so allow `66,807` as `66807` and `1,545` as `1545`.
6. Comparative words have no numeric escape — rewrite the sentence (`ทำนายผลได้เหนือกว่า PE เดี่ยว` instead
   of `ดีกว่า PE เดี่ยว`) rather than widening the list.
7. Numbers in the report body must match the sources; the gate does not check that, you do.

Success line is exactly `PASS`; the run ends with `FAIL` plus one line per defect otherwise.

## check_header.py — the dispatch header gate

Usage: `python3 bin/check_header.py <order.md>`. Enforces that ORDER/TO/JOB/DONE/FORMAT/REPORT fields stay
≤50 characters each.

The usual failure is REPORT: a full artifact path blows the limit. Keep the field short
(`REPORT: gate PASS + report_grit.md`) and put absolute paths in the body of the order file.

## Reporting

Quote the gate line (`PASS`) and the number list you allowed, so a reader can re-run the same command.
When a gate was skipped because the engine/route was unavailable, say which check did not run instead of
implying the full chain ran.
