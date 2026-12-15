# Machine-readable manual for the team stack

When the owner asks for "a manual", "the book", or "docs for it" about the operating system (engines, quotas,
routing, gates, cron, rules), the useful artefact is **data, not prose**: an agent can load it and act on it, and a
human can read it. Ship one document in two formats that provably say the same thing.

## Build it, don't write it twice

```python
# bin/manual_build.py — single source dict, two renderings
data = doc()                                  # plain dicts/lists/strings
json.dump -> manual/system.manual.json        # indent=2, ensure_ascii=False
yaml.safe_dump -> manual/system.manual.yaml   # allow_unicode=True, sort_keys=False
assert json.loads(json_text) == data and yaml.safe_load(yaml_text) == data
```

- A hand-maintained pair diverges on the first edit, and the drift is invisible because both files still parse.
  Regenerate both from one dict and assert round-trip equality on every build; print `validate json: ok /
  validate yaml: ok` so the run itself is the evidence.
- A YAML library is a **build-time** dependency only (`pip install --quiet pyyaml`). The artefact is plain text, so
  nothing at runtime needs it — do not add it to a job's imports to satisfy the builder.
- Also emit a short `.md` (heading + the three lists a human skims: how to use, engine roster, pitfalls) generated
  from the same dict, so the prose cannot disagree with the JSON either.

## Sections that earn their place

| section | why it is load-bearing |
|---|---|
| `layout` | which path is real: `/shared` = host `/root/hermes_shared`, host-only `~/.hermes/scripts`, `/tmp` is tmpfs |
| `rules` | money caps, the edit zone, gate commands, what must never be touched |
| `engines[]` | name, provider, default model, daily quota **and scope**, cost, role, `blocked`, one measured note |
| `routing` | kind → primary → fallback chain, plus which filter files (fire list, dead list, quota) apply |
| `gates_and_tools[]` | script, what it checks, what exit 0 means — this is what a session actually runs |
| `cron_jobs` | id, name, schedule **with its timezone**, mode (agent / script / no_agent), delivery |
| `workflows` | the 3–5 recipes the owner asks for repeatedly, as ordered steps |
| `pitfalls` | the failures that cost a session's time, one line each, mechanism included |
| `open_items` | decisions waiting on the owner — the part a human reads first |
| `glossary` | ORDER, gate, dead list, skip file, battery, fire list |

## Rules for the content itself

- **Name the source of truth inside the document**: the scripts win. Add a line like "if the document and the live
  state disagree, trust the live state and fix the document" so a future session does not quote stale numbers back
  at the owner.
- **Every quota/limit carries its scope.** "300/day" is wrong if the limit is per organisation rather than per key;
  "20/day, org-level, extra keys do not help" is what prevents a wasted signup.
- **Schedules need their timezone in the same field.** A job created through the scheduler may land in UTC while the
  others carry the local offset, so the same "08:00" runs seven hours apart. Record `schedule` + offset and tell the
  reader to read `next_run` before promising a time.
- **Do not let the document become evidence.** It is a map, not a measurement: after any claim that matters, run the
  command (`SHOW_CHAIN=1 bash bin/route.sh <order>`, the job list, `quota_guard.py status`) and quote that.
- Keep it under ~20 KB per format. A manual that needs paging is a manual nobody loads.

## Where the house style lives

Style rules for deliverables are repo files, not skill prose: `guides/WRITE_TH.md` and `guides/WRITE_EN.md` (banned
filler, number/date formats, transliteration, before-send checklist), enforced by a scanner plus a wrapper that also
runs the number gate. Point the manual at them and keep the banned-word list in the guide — the scanner reads its
rules from code, so the guide must not disagree with it.
