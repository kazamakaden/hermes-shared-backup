# Plugins & Skills: finding, installing, verifying

## 1. Where the good stuff lives (verify before recommending)

Check live numbers with the GitHub API before suggesting a repo — star counts and last push date change, and stale numbers get caught:

```python
urllib.request.Request(f"https://api.github.com/repos/{owner}/{repo}", headers={"User-Agent": "x"})
# -> stargazers_count, pushed_at, description
```

Known anchors (re-verify, do not quote from memory):

| Repo | What it gives you |
|---|---|
| `obra/superpowers` | Full agent development methodology as skills (brainstorming, writing-plans, TDD, systematic-debugging, code review, worktrees, verification-before-completion). Ships a documented Hermes install path. |
| `NousResearch/hermes-official-plugins` | First-party Hermes plugins (Home Assistant, Spotify, Claude Subscription DirectSDK, agent-importers, mcp-serve). `hermes plugins install <name>`. |
| `NousResearch/hermes-labs-plugins` | Experimental Nous plugins, community tier. |
| `anthropics/skills` | Anthropic's reference implementations of the Agent Skills format. |
| `mgechev/skills-best-practices` | How to write skills well, validate them with an LLM, keep context lean. |
| `VoltAgent/awesome-claude-code-subagents` | 100+ subagent definitions. |
| `ComposioHQ/awesome-claude-skills` | Curated skill list. |

Skill frameworks are harness-agnostic in content but harness-specific in install; always check the repo README for a `### Hermes Agent` section before inventing a manual copy step.

## 2. Check what is already installed first

The user's follow-up to a recommendation list is almost always "so do we already have these?". Answer from the live install, not from the list:

```bash
ssh -i /root/.ssh/id_ed25519_full root@172.17.0.1 'export PATH=/root/.local/bin:$PATH; \
  hermes plugins list; \
  find ~/.hermes/skills -name SKILL.md | wc -l; \
  ls ~/.hermes/plugins'
```

- `hermes plugins list` prints a rich table (bundled plugins included); pipe through `grep -oE "^│ [a-z0-9-]+"` to get plain names on a narrow terminal.
- Skills live in `$HERMES_HOME/skills/<category>/<name>/SKILL.md`; `.archive/` counts are not active skills.
- Overlap is the norm: most superpowers topics (TDD, debugging, code review) already exist as local skills. Say plainly which parts are new (the plugin bundle, its hooks/bootstrap) vs already covered, instead of implying a full duplicate install.

## 3. Install from the host CLI

```bash
hermes plugins install <owner>/<repo> --enable            # from the catalog or repo URL
hermes plugins install <owner>/<repo> --enable --force    # after reviewing a scan block (see below)
hermes plugins remove <name>                              # rollback, hand this to the user in the report
```

- Needs the host CLI on PATH: `export PATH=/root/.local/bin:$PATH` (Docker-backed sessions reach it over `ssh ... root@172.17.0.1`).
- Install lands in `~/.hermes/plugins/<name>/` and the gateway reloads plugin hooks on the spot ("Gateway reloaded plugins — active in the running gateway now: hooks"). A running *session* still keeps its old skill list: a fresh session is needed before new skills auto-trigger. Superpowers on Hermes has no post-compaction hook, so a very long compacted session loses its bootstrap.
- `Skipped Node deps — run hermes plugins install again to retry` is a retry hint, not a failure.

## 4. Security scan block: read the findings, then decide

Community plugins can end with:

```
Decision: BLOCKED — Blocked (community source + caution verdict, N findings). Use --force to override.
```

Before forcing:

1. Re-run the same install command and grep the table for severities: `hermes plugins install ... | grep -iE "critical|high|medium|total|verdict"`.
2. Read *paths*, not just categories. `destructive`/`persistence`/`exfiltration` hits inside `.md` docs, `docs/plans/`, `RELEASE-NOTES.md`, `tests/` and per-harness install notes (`.opencode/`, `.pi/`) are untrusted example text, not code Hermes will execute. `rm -rf` in an INSTALL doc and `printenv` in a SKILL prose line are the classic false alarms.
3. A blocking finding in runtime code (the Hermes hook/plugin entry, or an install script that runs at load) is the one to actually stop on — report and ask.
4. For a well-known repo whose findings are all docs/tests, `--force` is the right call for this user (he says "you go do" and wants the result).

Always report: verdict + finding count, where the hits actually sit, that you forced it, and the exact `hermes plugins remove <name>` rollback line.

## 5. Reporting a repo shortlist to Kamin

- Thai, short, plain: one line per repo saying **what it does for me**, not the repo's own tagline. Avoid jargon like "bootstrap hook", "methodology", "subagent"; if a term needs explanation, drop the term.
- Group by purpose: "ติดตั้งใช้เลย" / "ไว้ทำให้ skill ดีขึ้น" / "list รวม ๆ". Stars + last-updated date are the evidence line.
- Verify the 2-3 repos you actually list; do not paste Chinese-language list repos into the shortlist — it reads as noise and prompts "why it china i no understand".
- Close with one concrete offer (install this / summarize that), not a menu of five.
