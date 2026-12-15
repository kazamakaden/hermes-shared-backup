---
name: git-advanced
description: "Git recovery, rebase, worktrees, and bisect."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [git, rebase, reflog, worktree, bisect, recovery, branching, conflicts]
---

# Advanced Git

Recover lost work, rewrite history safely, run parallel branches without
stash-juggling, and find the commit that broke things.

## When to Use

- "I lost my commits", "undo the merge", "this branch diverged".
- Cleaning a branch before review; resolving conflicts without panic.
- Two agents or features need the same repo at once.
- A regression needs a precise culprit commit.

## 1. Recovery (almost nothing is ever lost)

```bash
git reflog --date=iso | head -30        # every HEAD move, ~90 days
git branch rescue HEAD@{3}              # pin a lost commit to a branch
git reset --hard HEAD@{1}               # go back one move (only if unpushed)
git show <sha> --stat                   # inspect before restoring
git fsck --lost-found                   # dangling commits after gc
```

Detached HEAD: `git switch -c rescue` to keep the work. Wrong-branch commit:
`git cherry-pick <sha>` onto the right branch, then reset the old one.

**Rule:** `--hard`, `filter-repo`, and `push --force` apply only to commits
that exist nowhere else. Verify with `git branch -r --contains <sha>` first.

## 2. Undo table

| Want | Command | Remote-safe |
|---|---|---|
| Unstage a file | `git restore --staged f` | yes |
| Discard local edits | `git restore f` | yes |
| Amend last commit | `git commit --amend` | only if unpushed |
| Undo last commit, keep changes | `git reset --soft HEAD~1` | only if unpushed |
| Undo a pushed commit | `git revert <sha>` | yes |
| Undo a merge | `git revert -m 1 <merge-sha>` | yes |
| Save work temporarily | `git stash push -u -m "wip"` | yes |

`git stash list` → `git stash pop` (don't forget it exists — it is the classic
"where did my work go" answer).

## 3. Rebase and conflicts

```bash
git fetch origin && git rebase origin/main
git rebase -i origin/main        # squash, reword, drop, reorder
git rebase --continue | --skip | --abort
git config --global rerere.enabled true   # replays resolved conflicts
```

Conflict loop: `git status` → edit only the conflicted hunks → `git add <file>`
→ `--continue`. Never `--skip` a conflict you do not understand; it silently
drops the other side's change. `--abort` is always available and costs nothing.

Before a rebase: `git branch backup/pre-rebase`. It takes a second and makes the
whole operation reversible.

**Never rebase a branch someone else has pulled.** Rebase your own branch onto
main; merge shared branches.

## 4. Worktrees (parallel work, one clone)

```bash
git worktree add ../repo-feature-a feature/a
git worktree add -b feature/b ../repo-feature-b origin/main
git worktree list
git worktree remove ../repo-feature-a     # when done
```

Each directory has its own checkout and index but shares the object store. Use
this instead of `git stash` when running two agents or testing two versions at
once — the main working tree is never disturbed.

## 5. Bisect

```bash
git bisect start
git bisect bad                 # current commit is broken
git bisect good v1.4.0         # last known-good tag
git bisect run ./test.sh       # exit 0 = good, 1 = bad, 125 = skip
# commit message prints the culprit
git bisect reset
```

A script that fails for environmental reasons gives false culprits — make the
test deterministic, or return 125 to skip.

## 6. Cherry-pick and ranges

```bash
git cherry-pick <sha>
git cherry-pick A^..B          # inclusive range
git cherry-pick -x <sha>       # records the source sha in the message
```

Picking a merge commit needs `-m 1`. If the pick conflicts, resolve and
`--continue`; `--abort` restores the previous state.

## Pitfalls

- `push --force` on a shared branch erases others' commits. Use
  `--force-with-lease` and only on your own branch.
- Rebasing rewrites SHAs; open PRs and CI runs pointing at them break.
- `git checkout .` discards unstaged work with no prompt.
- Line-ending or permission churn makes every rebase conflict; set
  `core.autocrlf` and check `git diff --stat` for mode changes.
- `git clean -fd` deletes untracked files permanently — dry-run with `-n` first.
- Worktrees share refs: deleting a branch checked out in another worktree fails
  until you remove that worktree.

## Verify

- [ ] `git status` clean and `git log --oneline --graph -10` shows the intended shape
- [ ] `git diff origin/main...HEAD --stat` matches the claim about the change
- [ ] Tests still pass after rebase/conflict resolution
- [ ] Recovery: the lost commit is reachable from a branch, not just the reflog
