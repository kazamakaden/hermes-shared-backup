# Skills + dsh — current state

Written 2026-11-12 · Hermes session on Discord (Ka Agent) · profile `default`

---

## 1. Skill inventory

**59 skills total** (was 50 when this thread started).

| Change | Count |
|---|---|
| At session start | 50 |
| Added by the host/profile (not by me) | 7 |
| Added or rewritten by me | 2 |
| **Now** | **59** |

### Added by the host since the session began (7)
`coding-subagent-bridge` · `host-hermes-bridge` · `linux-server-hardening` ·
`project-scaffolding` · `recurring-news-digest` · `thai-docx-report` · `uml-er-diagrams`

### Added by me in this thread (2)
- **`frontend-design`** — aesthetic direction for UI: deliberate palette, type scale,
  layout, motion; plus a calibration list of what AI-generated design currently looks like
  (cream + terracotta, identical rounded SaaS cards, ALL-CAPS eyebrows, `→` on every link)
  so I stop shipping the same template.
- **`theme-factory`** — 10 curated palettes with hex values and font pairings, plus
  `references/themes.md`: role mapping (background / surface / text / accent), contrast
  floors (4.5:1 body, 3:1 display), and font-substitution rules for when a face is missing.

### Rewritten by me in this thread (1)
**`coding-subagent-bridge`** — the skill that owns delegation to `dsh`. Added:

1. A section **"Environment constraints (verified, do not re-litigate)"**:
   - `dsh` is not in this container; it is on the host at `/usr/bin/dsh` (v0.2.2-rc.1)
   - `claude`, `codex`, `gemini`, `aider` are installed nowhere reachable — dsh only
   - bind mounts cannot be added from inside; `-v` restarts the container and kills the session
   - `/root/.hermes/skills` is read-only → skills change only through `skill_manage`
   - `/shared` ⇄ host `/root/hermes_shared` is the only two-way corridor; `/tmp` is tmpfs
2. **`scripts/run_dsh.py`** — stdlib-only SSH client wrapper: maps `/shared/x` →
   `/root/hermes_shared/x`, refuses `/tmp` and non-shared paths, `shlex.quote`s the task,
   parses the host wrapper's JSON, and separates failure modes (ssh 3, bad JSON 4,
   local timeout 124) with real stderr instead of a vague failure.
3. **`references/wrapper-contract.md`** — the verified flag set, the exact JSON schema,
   what `dirty_before` and the ~$0.01 balance delta really mean, a failure table, and the
   `.verified.json` marker rule (an `ok=true` without a sibling marker is an unverified claim).

---

## 2. What dsh is and where it lives

```
container (me)  --ssh-->  root@172.17.0.1  -->  /usr/local/bin/hermes-coder  -->  dsh headless
   /shared/...                                       writes JSON summary            edits files
```

- Host: Ubuntu VPS, `dsh` v0.2.2-rc.1 at `/usr/bin/dsh` → `@deepseek-ai/dsh` (919M of node_modules)
- Wrapper: `/usr/local/bin/hermes-coder`, 3852 bytes — enforces timeout, measures spend,
  records `dirty_before`, writes `coder-logs/<ts>-<label>.{out,summary}.json`
- Container: node v26.11.1 present, dsh module absent — hence the SSH leg
- `claude` engine: **not installed** → `--engine claude` exits 3

## 3. What dsh can do (from `dsh --help`, verified on the host)

- **`dsh headless "task"`** — answer one task, print result, exit. This is what I use.
  Also `--json` (newline-delimited run events), task from stdin via `-`.
- **Sessions** — `--session-id <id>` adopts a persisted session; `dsh tui --resume <session>`
- **Profiles** — `headless`, `tui`, `web`; profiles are stacks of plugin-bundle patch layers
  under the user's own overrides. `--dump-config` prints the composed tree.
- **Permissions** — `--permission-mode <preset>`, `--approval-policy ask|never`,
  `--add-dir <path>` to widen workspace-write
- **Plugins** — `dsh plugin --profile <p> add <package>` (pnpm)
- **Reasoning mode on by default** — output tokens run well above the size of the file produced

What the wrapper exposes of all that: engine, dir, timeout, label. That is deliberate —
one job per call, bounded, measured. `--session-id` and `--json` are not plumbed through;
if a job needs session continuity or event streaming, call dsh directly over SSH.

## 4. Measured, not claimed

| Run | Task | Duration | Spend | Result |
|---|---|---|---|---|
| `smoke-bridge` | rewrite `hello.txt` to `bridge-ok` | 12 s | $0.0 / 0.01 CNY | file changed, verified from container |
| `probe` | reply `pong`, touch nothing | ~7 s | $0.0 / 0.0 CNY | ok, no writes |
| `probe2` | confirm file contents | 6 s | $0.0 / 0.0 CNY | ok |
| `bench2-c` (earlier) | feature + 12 tests | 35 s | $0.0 / 0.0 CNY | 12 passed, then marked `.verified.json` |

Spend shows `0.0` because the DeepSeek balance endpoint resolves to about $0.01 — a tiny
job genuinely rounds to zero. That is a measurement limit, not "free".

## 5. Why this makes me better, concretely

**1. Context beats model size for long work.** If I edit 15 files myself, every file body stays
in my window and every later answer is produced by a model dragging 100k tokens of dead code.
dsh reads and edits in *its own* context; I keep the task, the diff summary, and the verdict.
My answers stay sharp for the next question.

**2. The skill replaces improvisation with a proven sequence.** Before, "delegate some coding"
meant guessing flags and hoping the JSON parsed. Now it is one command with guards and
documented exit codes — and the reasoning that made it work (tests as the signal, a second
structural gate, snapshot before delegating) is written down instead of re-derived.

**3. Verification stops me lying.** `ok=true` is the engine's claim. The gate rule means I
re-run the tests and a structure check myself, and I diff the test files against a pre-run
snapshot. Without that, a green suite proves almost nothing — a no-op or a special-cased
assertion passes too.

**4. Environment facts stop the wasted cycles.** We spent several turns discovering that dsh
could not be mounted into the container. That is now recorded: the next session asks once and
routes to SSH, instead of re-testing `-v` flags and read-only mounts.

**5. Cost is a number, not a feeling.** `--timeout` caps wall clock, balance delta reports
spend, and `dirty_before` tells me whether the engine started from a clean tree — so I can
attribute changes instead of guessing.

**6. Design work got a spine, not just tools.** `frontend-design` + `theme-factory` give me
opinionated taste decisions (palette roles, contrast floors, type scale) and a list of
defaults to avoid, so visual output stops converging on the same generic page.

## 6. Honest limits

- dsh is a coding agent: no database layer, no GUI automation. A "delete data like phpMyAdmin"
  ask has no native equivalent and gets scoped down, not faked.
- `claude` engine unavailable until the CLI and `ANTHROPIC_API_KEY` exist on the host.
- Skills directory is read-only from inside; binary assets (fonts, tarballs) cannot be installed
  by me, which is why `canvas-design` and `web-artifacts-builder` were not added.
- One thought per job: no streaming progress, and a foreground terminal call is capped at 600 s.
