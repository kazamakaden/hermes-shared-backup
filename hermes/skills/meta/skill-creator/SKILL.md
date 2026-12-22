---
name: skill-creator
description: "Build, validate, and improve agent skills."
version: 1.0.0
author: Hermes Agent (adapted from anthropics/skills)
license: Apache-2.0
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [skills, meta, authoring, validation, evals, self-improvement]
---

# Skill Creator

Build a skill, prove it works, then improve it. A skill is a folder with a
`SKILL.md` plus optional `scripts/`, `references/`, `templates/`, `assets/`.
The index only shows `name` + `description` (~100 tokens); the body loads only
when the skill is judged relevant. Write for that two-stage read.

## When to Use

- The user asks for a new skill, or to fix/upgrade an existing one.
- You just solved something non-obvious that will recur: a tool quirk, a
  multi-step workflow, an API with bad docs, a preference the user corrected.
- A skill you loaded was missing a step or had a wrong command.

Do **not** create a skill for a one-off task, for facts that belong in memory
(who the user is, environment constants), or for something a single existing
skill already covers — extend that skill instead.

## Workflow

1. **Pin the trigger.** Write the sentence the user would actually say
   ("make a PDF fillable", "deploy this to fly.io"). That sentence becomes the
   description. Collect 2–3 real examples of input → desired output.
2. **Outline before writing.** List the steps an expert would take, the tools
   each step needs, the decision points, and where a naive attempt fails.
   If you cannot name a verification step, you do not understand the task yet.
3. **Write the SKILL.md.** Concrete commands and code over prose. Every
   instruction should change what the agent does.
4. **Add only the support files that earn their place.** Big reference tables →
   `references/<topic>.md`; anything deterministic and reusable (parsers,
   validators, generators) → `scripts/`. Never duplicate what is already in
   the body.
5. **Validate** with `python3 scripts/validate.py <skill-dir>` (below), then
   load it once with `skill_view(name)` and follow it literally on a test case.
6. **Iterate.** Log where you hesitated or guessed; that is the flaw. Rewrite
   that section, not the whole file.

## Description Rules (the highest-leverage 60 characters)

- Hard limit **60 characters**. The index truncates and the skill stops matching.
- Lead with the trigger, not the category: `Fill and extract PDF forms.` not
  `A comprehensive PDF toolkit`.
- Include the nouns a user types: file types, tool names, product names.
- Never reuse the category name (`productivity`, `creative`) as the description.
- No version numbers, no "Use this skill to", no trailing period required.

## Progressive Disclosure

- Body target: under ~150 lines / 2k tokens. Hard ceiling ~500 lines.
- Keep the *decisions and gotchas* inline; move *lookup material* to
  a topic file under `references/` and say exactly when to load it ("read
  the API notes before writing a request").
- Scripts exist to be executed, not read. Document usage (`--help`) in one line
  and keep the implementation out of the model's context.
- Do not paste secrets, tokens, or user data into any skill file.

## Writing Style

- Imperative, one instruction per bullet. No backstory, no dates, no PR numbers.
- Explain *why* only where a smart agent would otherwise cut the corner
  ("`-ss` before `-i` is faster but keyframe-inaccurate").
- Every workflow ends with a **Verify** step that produces observable output
  (exit code, row count, screenshot, file size).
- Include a **Pitfalls** section with the failures you actually hit.
- Mark destructive commands and require confirmation.

## Validate

```bash
python3 scripts/validate.py /path/to/skill-dir
```

It checks: valid frontmatter, `name` matches the directory, description ≤ 60
chars and non-empty, body length, referenced files exist, and no absolute
paths. Fix every error; warnings are judgment calls.

## Install in Hermes

- Skills live in `$HERMES_HOME/skills/<category>/<name>/SKILL.md` (often
  `~/.hermes/skills`). Profiles use their own root.
- Use `skill_manage` — `create` for a new skill, `patch` for a fix,
  `write_file` for scripts/references, `delete` to remove. The terminal
  sandbox mounts `skills/` **read-only**, so shell writes there fail.
- After writing, call `skills_list()` to confirm the index picked it up, then
  `skill_view(name)` to read what the model will actually see.
- When updating an existing skill, prefer a targeted `patch`; read it first
  with `skill_view`.
- `skill_manage` returns `lint_warnings` on every write: missing `author`, no
  `## When to Use` section, or a reference path the body names that is not on disk.
  Treat them as part of the task — patch the frontmatter/section or write the missing
  file — because the next reader trusts the conventions.
- A batch is atomic: one unparseable frontmatter string rolls back every operation in
  the call, so create a skill before writing its support files and re-check the
  frontmatter whenever a multi-op batch fails.
- Porting a whole upstream skill tree (another framework's `skills/` folder) has its own
  triage and adaptation rules: `references/porting-upstream-skills.md` — compare by coverage
  not by name, consolidate many small data files into one `references/` file, and remember
  binary assets (fonts, tarballs, PDFs) cannot cross the text-only write path; substitute or
  drop them and say which.

## Evals (when the skill matters)

1. Write 5–10 test prompts, including 2 that should **not** trigger the skill.
2. Run each in a fresh context, with the skill available, and record pass/fail
   against the stated output.
3. Trigger failures are description problems; output failures are body
   problems. Fix the right one.
4. Keep the prompts in an evals file under `references/` so the next revision
   can re-run them instead of re-inventing them.

## Pitfalls

- **Diary instead of procedure.** "We tried X and it failed" is not reusable.
  State the rule the failure taught.
- **Description that describes the skill to a human** rather than the moment to
  use it → never triggers.
- **Kitchen-sink skill.** Two unrelated capabilities in one file means neither
  loads cleanly. Split them.
- **Unquoted colon in frontmatter.** `description: Design: palette and type.` fails YAML
  parsing and rolls back every skill in the batch; quote the string instead.
- **Untested commands.** Flags drift (`--flag` vs `--flag=true`). Run the
  command before shipping it, or mark it as unverified.
- **Duplicating another skill.** Check `skills_list()` first; extend the
  neighbour with a patch.
- **Stale duplication.** Once a lesson moves into SKILL.md, delete it from
  `references/`.

## Lint the library (after any skill edit)

Run the linter over every installed skill (local + plugin):

```bash
python3 /root/hermes_shared/bin/skill_lint.py        # VPS copy (host path)
python3 scripts/skill_lint.py                        # same script shipped with this skill
```

It checks the agentskills.io rules enforced here: `SKILL.md` <= 500 lines,
frontmatter `name` == folder name (lowercase/hyphens), `description` present
and <= 1024 chars, no nested `references/*/*` folders, no README/CHANGELOG
inside a skill dir. `errors=0` is the ship gate; `desc-no-Use-when` warnings are
advisory and inherited from Hermes' original catalog.

When a skill passes 500 lines, split it: `python3 /root/hermes_shared/bin/skill_split.py
<skill>/SKILL.md "Section Title" --out references/<topic>.md` moves a `## ` (or
`# `) section out and leaves a heading + pointer in place. Always back up first
(`tar czf /root/hermes_shared/backups/...`). Verify with the linter, never by eye.

Splitting is text surgery — three things it breaks that the linter will not catch:

- **Line count creeps back over 500.** Each stub adds heading + pointer + blank
  line, so a file cut to 497 lands at 501. After the split, collapse `\n{3,}` to
  `\n\n` and re-run the linter; if still over, move one more section.
- **Repeated stub headings read as clutter.** Several adjacent sections moved to
  the same file (Deck Rules, Prototype Rules, Typography, Color …) collapse into
  one heading listing them plus one `Full details: references/<file>.md.` line.
- **In-body cross references go stale.** Prose saying "the patterns listed below",
  "see PERSONALITY AND SOUL below", "patterns above" still points at removed text.
  Grep the trimmed SKILL.md for `below` / `above` and rewrite each hit to name the
  references file, or the reader is told to look at a section that no longer exists.

Consolidate, don't narrate: move sections, keep the `## Title` heading + pointer in
place so section order and any table of contents still resolve.

## Done Checklist

- [ ] Trigger sentence matches how the user speaks
- [ ] Description ≤ 60 chars, no category name
- [ ] Every command ran at least once, or is labelled unverified
- [ ] A Verify step with observable output exists
- [ ] Support files referenced by relative path and actually present
- [ ] `skills_list()` shows it; `skill_view()` reads cleanly
- [ ] `python3 /root/hermes_shared/bin/skill_lint.py` reports `errors=0`
- [ ] SKILL.md ≤ 500 lines; heavy detail in `references/` one level deep
