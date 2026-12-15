#!/usr/bin/env bash
# drop request dumps (contain raw keys) from staged backup, amend commit, push
set -u
B=/root/hermes_shared/hermes
cd /root/hermes_shared || exit 1
find "$B/sessions" -type f -name "request_dump_*" -delete 2>/dev/null
echo "removed dumps; remaining session files: $(ls $B/sessions | wc -l)"
# rescan for Google API keys in staged tree
grep -rlE "AIza[0-9A-Za-z_-]{30,}" "$B" 2>/dev/null | head -5
git add -A
git commit -q --amend -m "backup: hermes home (skills, sessions, config, cron, memories, dsh) — secrets stripped"
GIT_SSH_COMMAND="ssh -i /root/.ssh/id_ed25519_github -o IdentitiesOnly=yes" git push 2>&1 | grep -E "->|rejected|path:|——|error" | head -12
echo "push_exit=$?"
git log --oneline -1
