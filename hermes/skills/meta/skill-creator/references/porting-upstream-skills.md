# Porting an upstream skill package into a profile

Applies when the user points at a downloaded skill set (a `skills/` tree from
another agent framework, a marketplace checkout, a tarball) and asks to install
some of it. The local skills tree is mounted read-only, so nothing can be `cp`-ed
in; every byte has to cross `skill_manage`'s text interface.

## Triage before writing anything

1. **List what is already installed** (`skills_list`) and compare by coverage, not by
   name. An upstream `docx`/`pptx`/`xlsx` trio is redundant when a local
   `microsoft-office` skill already carries python-docx/pptx/openpyxl scripts — adding
   it creates two skills fighting over the same triggers and dilutes selection.
2. **Sort candidates into three buckets:**
   - *portable* — SKILL.md plus text-only support files: install as-is (adapted).
   - *consolidatable* — many small data files (theme palettes, model lists, colour
     scales): merge into ONE `references/<topic>.md`. Ten 500-byte files become one
     5 KB reference that reads in a single load.
   - *binary-dependent* — fonts (`.ttf`), archives (`.tar.gz`), PDFs, images: cannot cross
     the text interface. Either skip the skill, or replace the dependency with a
     documented fallback (a font-substitution table beats 5.6 MB of bundled faces).
3. **Say what was dropped.** A ported skill that silently lost its assets fails at the
   step that needed them. Name the missing piece and the substitute in the same breath.

## Environment-driven adaptations to make every time

Upstream packages target a different runtime. Rewrite these references while porting,
or the skill will instruct a future session to run commands that do not exist here:

- `create_file` / `str_replace` / "artifacts" → the local `write_file` / `patch` tools, or
  a plain file in the workspace.
- "open a fresh Claude conversation to test the doc" → a `delegate_task` subagent.
- Claude.ai connector talk (Slack/Drive MCP) → here only if a connector is actually
  connected; otherwise ask the user to paste the content.
- Hardcoded brand palettes belonging to the upstream vendor → drop, or generalise; the
  user's own brand wins.

## Install mechanics

- `skill_manage(action='create', name=..., category=..., content=<full SKILL.md>)` lands it
  under the right category and registers it immediately; no restart needed.
- `skill_manage(action='write_file', file_path='references/...')` for the consolidated data
  file. Do this AFTER the create in the same batch — an op that targets a skill still being
  created in the same call is ordered correctly, but a later call keeps the failure isolated.
- Quote the description. `description: Design: palette and type.` fails YAML parsing
  (`mapping values are not allowed here`) and **aborts the whole batch**, rolling back every
  skill in it. Use `description: "Design - palette and type."`.

## Lint conventions the writer enforces

`create` returns advisory findings; clear them the same pass instead of leaving debt:

- `author` in frontmatter — every peer skill has it.
- a `## When to Use` section near the top with trigger conditions AND skip conditions.
- `dangling-reference` — the body mentions `references/x.md` before that file exists.
  Write the file first, or add the pointer last.

## After porting

- `skill_view(name)` and confirm `linked_files` lists every support file.
- Confirm the file actually exists on disk (a create that only registered the index entry
  looks identical from the tool's success message).
- Report the count delta and keep the ported skills' claims honest: state which parts you
  rewrote and why, rather than implying a byte-identical copy.
