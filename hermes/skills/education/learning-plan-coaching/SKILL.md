---
name: learning-plan-coaching
description: "Use when a user asks to learn coding or level up skills."
version: 0.1.0
author: Kamin, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Learning-Plan, Skill-Assessment, Coaching, Curriculum]
    related_skills: [test-driven-development, systematic-debugging, codebase-inspection]
---

# Learning-plan coaching

Assess a user's real skill level from artifacts, then build a plan they can execute on code they already own, with measurable gates and an examiner role.

## When to Use

- "What tier AI user am I?", "am I a software engineer or just vibe coding?"
- "Teach me how to level up" / "make me a study plan" / "I want to learn X properly".
- The user asks for a quiz, exam, or drill built from their own codebase.

Don't use for: writing the feature for them (`requesting-code-review`, `test-driven-development`), or a weekly commitments reset (`weekly-review-planning`).

## Procedure

1. **Assess from artifacts, never from vibes.** Collect proof before saying anything about their level (recipes: `references/evidence-gathering.md`): their own repos (git log, LOC, who authored what), active project state, provider/model config, past session history for self-descriptions (e.g. coursework channels, class questions).
2. **Place them on the ladder** (below) and say plainly which rung, backed by the specific evidence you found. Name the gap criteria as a short list, then stop — do not soften the verdict with praise-first framing.
3. **Build the plan on code they already own.** Never a fresh tutorial project. The most recent real project is the drill ground: read it → debug it → extend it → ship it.
4. **Make every week one measurable gate**: a count and a time box ("fix 8/10 planted bugs in 45 min without AI", "12-question quiz at 10/12", "≥3 self-written tests covering cases the old code missed"). Reject "understand X" as a gate.
5. **Deliver two artifacts**: a chat summary short enough to read in one screen, and the full plan + quiz written to disk. For this user's host use `/root/hermes_shared/guides/<topic>-plan.md` and `...-w1-quiz.md` (container path `/shared/guides/`). Answer key goes at the bottom of the quiz file under a "don't open before doing" heading.
6. **Offer the examiner role explicitly** — random questions drawn from their real code, or a `drill/bugs` branch with planted defects for the debug week. Prep games, not more reading lists.

## The ladder (state it in these terms)

1. **Chat user** — asks, copies answers.
2. **Power user** — uses tools, files, workflows.
3. **Vibe coder** — gets running apps out of an AI.
4. **Orchestrator** — runs agents on their own server, issues protocol-style orders, demands evidence (git log, screenshots, live balance) before accepting work.
5. **Software engineer** — hand-writes and edits code, reads stack traces unaided, explains every line of AI-written code, writes their own edge-case tests, owns design trade-offs.

Orchestrator ≠ engineer. The gap is not tooling; it is that they have never had to explain or repair the code themselves. Say that in one sentence — it is the whole diagnosis.

## Pitfalls

- **Flattery destroys the deliverable.** An assessment without evidence and a named gap is worthless; the user asked precisely because they suspect the answer. Lead with the verdict, then the evidence, then the gap.
- **Do not set them to write new code from scratch in week 1.** Reading and repairing existing code builds the missing skill (comprehension + diagnosis) faster than greenfield work, and produces a pass/fail signal instead of a half-finished repo.
- **Do not let practice projects multiply.** If the existing project is not yet readable end-to-end, a new one becomes another unreadable pile. State this as a warning in the plan.
- **The plan must forbid AI for the first pass.** Encode "15 minutes trying alone before asking", and "no AI in the first 45 minutes" for debug drills. Without the time box the plan collapses back into vibe coding.
- **Ground the quiz in real files and line-level behavior** of their project (why this guard runs before that one, what happens when a payload key is missing) — not language trivia. Verify the project actually runs first so the drills are executable.
- **Deliver in the user's language.** Kamin is Thai-speaking: plan, quiz, and chat summary in Thai; keep code identifiers, file paths, and commands in English.
- **Give the read command, not just the path.** Kamin will `cd` into a `.md` file or execute it and hit "Not a directory" / "Permission denied". Always pair the path with `cat <path>` (or `less -R`), and say plainly that `cd` is for directories only.
- **Verify the written files landed** with `ls -la /shared/guides` in the sandbox and the host path over ssh. Do not check with `tail -N`: alphabetically early new filenames fall outside the tail and look missing.

## Support files

- `references/evidence-gathering.md` — commands that produce hard evidence of skill level on this two-machine setup.
- `templates/learning-plan-4weeks.md` — Thai four-week plan skeleton with gates, proven shape.
