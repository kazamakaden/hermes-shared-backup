# Delivering a team-built artifact (doc, page, guide)

The owner rarely wants "the team worked on it"; he wants a file he can open plus the numbers that say it is good.
This is the loop that produced shippable output with free engines only.

## 1. Rest the paid engines before dispatching

Peak hours bill double and unattended work multiplies it. Mark the paid seat dead, regenerate the skip file, and
prove routing with a dry run before the first call:

```
python3 bin/mark_dead.py --engine deepseek --reason "peak 2x, free only"
python3 bin/quota_guard.py skipfile                    # must list the engine
SHOW_CHAIN=1 bash bin/route.sh /tmp/order_code.md     # chain shows groq/cer/cf, no paid seat
```

State which engine produced which artifact when reporting; "free" is part of the answer, not a footnote.

## 2. Dispatch, then extract before judging

Order header through `check_header.py`, then the brief through `research.py` prefixed `CODE_TASK:` (see
`order-precheck`). Extract the fenced block from the reply first — a model that wraps the answer in prose did not fail,
and scoring the whole reply reads as zero.

## 3. Verify the artifact against its source, not against its own claims

A free writer's failure mode is invented specifics: install commands that do not exist, prices, counts. Compare every
command and number in the artifact with the vendor page or the provider's own API output, and replace the invented ones
before the file ships. In one run, three of eight `npx shadcn add …` lines in the team report were fabricated and were
caught only by reading them beside the vendor doc.

## 4. Fix rounds: name the defect, keep the round count

Feed back the specific defect list (not "make it better"), one round at a time, re-measuring after each: reduced-motion
block, units in ms, non-interactive elements out of the tab order, CSS specificity, fixed header overlapping the first
heading. Three short rounds beat one rewrite order, and each round is a recorded measurement.

## 5. Prove the page in a browser, not in prose

Serve the build in-container and assert computed values with Playwright (`delivery-gates` →
`references/frontend-rules.md`). Report `hover −2px`, `icon −4px`, `reduce = opacity 0.15s`, plus a desktop and a
390 px screenshot. Then score the deliverable per dimension with the measurement attached: a numeric score (59/100
with the failing dimensions named) is more actionable than PASS/FAIL and tells the owner whether polishing pays.

## 6. Deliverable shapes the owner asks for

| Ask | Shape |
|---|---|
| "write it in Thai and English" | two blocks per section, Thai first; the owner picks per part, never one translated blob |
| "write .md files" | one file per topic under `guides/`, ≤100 lines (house limit), checklist at the end |
| "make it a manual, .json and .yaml" | generate both from ONE Python dict, write, then `json.loads` + `yaml.safe_load` and assert both equal the source dict |
| "what did we do" | commits + ledger rows + measured numbers, grouped, with what is pending on the owner |

`pyyaml` is a build-time dependency of the manual generator only; the runtime checkers stay stdlib so they run on the
host without new installs.

## 7. Close the work

One ledger row (`growth/ledger.md`), one commit whose message carries the numbers, and the four-line report:
ทำอะไร / ได้อะไร / ติดอะไร / ต่ออะไร — with "ต่อ" naming the cheapest next action, not a wish list.
