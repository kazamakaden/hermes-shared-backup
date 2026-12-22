---
name: project-scaffolding
description: "Use when scaffolding a new project repo to spec."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [git, scaffolding, bootstrap, node, commits, verification]
    category: software-development
    related_skills: [github, git-advanced]
---

# Project Scaffolding

Creating a new project repo to a written spec: folders/files, `npm init`, split
commits, screenshot-ready verification output, and a first-push handoff when the
remote does not exist yet. Specs of this kind come from a teacher, a teammate,
Gemini, or the user — treat them as an exact contract.

## When to Use

- The user pastes a numbered setup spec ("create these folders and files, init
git, make 2 commits, run these commands so I can screenshot").
- Any first-time repo bootstrap where the deliverable is a committed tree plus a
  terminal transcript, not an app that already works.
- A follow-up step in a project already scaffolded this way (add a folder, add a
  commit, set up the remote).

## Procedure

1. **Locate the real workspace before writing anything.** `pwd` is the agent's
   home, not the user's project. Probe (`ls -la /workspace /shared ~`) and pick
   the empty, bind-mounted workspace directory; ask only if several look live.
2. **Read the spec once and extract the literal contract**: exact file paths,
   exact commit messages, which files belong to which commit, exact commands.
   Commit message text and file-to-commit grouping are graded; do not paraphrase
   or regroup for tidiness.
3. **Create the tree, then `git init -b main` first** (`git init -q -b main`).
   Initializing on `main` up front means the spec's `git push -u origin main`
   works as written; otherwise you need `git branch -M main` after the commits.
4. **Scaffold files with `write_file`, not heredocs**, and run the tool the spec
   names (`npm init -y`, `cargo init`, …) rather than hand-writing its output.
5. **Set the git identity repo-locally when there is no global config** —
   commits fail otherwise (`Author identity unknown`):
   ```bash
   git config user.name  "<account name from spec/user>"
   git config user.email "<account>@users.noreply.github.com"
   ```
   Use the account the user names; never invent a different one, and say in the
   report which identity you used and how to amend it.
6. **Commit in the spec's order, staging only that commit's files**
   (`git add .gitignore README.md docs/ && git commit -m "..."`), then prove the
   grouping with `git show --stat --oneline <sha>` per commit.
7. **Produce a screenshot-ready verification block.** Echo each command as a
   prompt line before running it, so the terminal shows `$ node -v` next to its
   output and the capture needs no explanation:
   ```bash
   echo '$ node -v' && node -v && echo '$ git log --oneline' && git log --oneline
   ```
   Then smoke-run the artifact the spec just created (`node src/index.js`) and
   confirm the working tree is clean (`git status --short`).
8. **Hand off the remote instead of faking it.** If no repo URL/credentials have
   been given, do not attempt a push: report that there is no auth on the box,
   then give both paths in one message — add the sandbox pubkey
   (`cat ~/.ssh/id_ed25519.pub`) as an SSH key on the account, or install `gh`
   and run the device flow — plus the paste-ready pair:
   `git remote add origin <URL>` / `git push -u origin main`. The device flow and
   headless-host keyring pitfalls live in the `github` skill's `references/auth.md`.

## Pitfalls

- **A fingerprint the user pastes is not proof of anything.** Host-key
  fingerprints prove the server's identity, never push rights, and a user key
  pasted as `SHA256:...` may come from the user's own machine. Check with
  `ssh-keygen -lf ~/.ssh/id_ed25519.pub` plus `ssh -T git@github.com`; if it is
  not this box's key, stop trading fingerprints and switch to
  `gh auth login --hostname github.com --git-protocol https --web`, which needs
  no key at all. On a docker backend that login has no live stdin, but it polls
  the device endpoint by itself — start it with `background=true, pty=true`, read
  the code from `process_manage poll`, put the code in chat, and poll again for
  `✓ Logged in as <account>`. Then `gh auth setup-git`, `gh repo create <name>
  --private`, `git remote add origin`, `git push -u origin main`.
- **Git does not track empty directories.** A spec that requires `docs/uml/` "so
  I can put my UML files in it" silently commits nothing; the staging commit
  then lacks the required path and the requirement fails on review. Add
  `.gitkeep` inside every empty directory and stage it with the directory.
- **`npm init -y` writes `package.json` wherever you run it.** Run it after the
  directory exists and *before* the commit that is supposed to contain
  `package.json`, or that file lands in the wrong commit.
- **Check the spec's branch name against `git init`'s default.** A spec whose
  push command says `main` fails on hosts still defaulting to `master`; init
  with `-b main` rather than fixing it later.
- **A directory path in the spec is a path, not a suggestion to nest deeper.**
  "current workspace" means the workspace root's own top level — do not create
  an extra project-name folder the spec never named unless asked.

## Reporting

Short, evidence-first: what was created (one line each), the verification output
verbatim, any extra check you added, then the identity/auth facts the user must
act on. No replay of the steps that produced it. Write in the user's language.

- **Name the machine with every path you hand over.** A sandbox path such as
  `/workspace` is meaningless to a user sitting at their own computer, and they
  will ask "that's on the VPS or on my PC?". Give three things: the container
  path, its host-side source (`findmnt -T /workspace -o SOURCE` resolves a
  bind-mounted workspace to a host directory like
  `/root/.hermes/sandboxes/docker/default/workspace`), and the
  `git clone <remote>` route for their own machine. When the prompt they paste
  is already `root@<their-box>`, drop the `ssh` hop from your command — sshing a
  host into itself fails on publickey and looks like your mistake.
- **If asked how the work got done, answer from the calls actually made** (direct
  terminal/file/git calls, or a delegated sub-agent), not from a general story
  about speed.

Starter files: `templates/readme-bilingual-th-en.md` (Thai+English project
README skeleton).
